#!/usr/bin/env python3
"""
PJ06 Full-Height 24-Row Side-Panel Falling Puzzle MSX1 32KB Flat ROM Builder
Demonstrates two vertical-aspect MSX1 SCREEN 2 (256x192, full 24 rows) layouts:
  1) build/pj06_tetris_side.rom  — Centered 10x20 Well + Balanced Left/Right 80px Side Panels
  2) build/pj06_drmario_side.rom — Left-Aligned 8x16 Bottle + Wide 160px Right Information Panel

Both ROMs reuse build/puzzle_assets/{tet,drm}_{pgt,pct}.bin (tiles 0..16) across Banks 0, 1, 2
and allocate tiles 32..191 (20x8 = 160 tiles per bank) as a 160x192px proportional slim-font
bitmap canvas with 16-byte incremental OTIR typewriter log (zero FPS drop) and PSG audio.
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

COMMON_HEADER = """
; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM ---
VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000

; --- RAM ($C000-$DFFF) ---
; 3 banks x 2048B mirror for tiles 0..255 (side panel uses tiles 32..191 = +$0100..+$05FF per bank)
RAM_PGT_MIR EQU $C000       ; $C000-$D7FF (6144B: Bank0=$C000, Bank1=$C800, Bank2=$D000)
RAM_PNT_BUF EQU $D800       ; 768B full 32x24 PNT buffer ($D800-$DAFF)
RAM_BOARD   EQU $DB00       ; 256B board grid (10x20=200B or 8x16=128B)
RAM_MARK    EQU $DC00       ; 256B match-4 clear mask (Dr. Mario)

; --- Shared Variables ($DD00-$DEFF) ---
VAR_BASE    EQU $DD00
V_FRAME     EQU $DD00
V_RNG       EQU $DD01
V_KEY_L     EQU $DD02
V_KEY_R     EQU $DD03
V_KEY_D     EQU $DD04
V_KEY_ROT   EQU $DD05
V_KEY_ROT_O EQU $DD06
V_KEY_DRP   EQU $DD07
V_KEY_DRP_O EQU $DD08
V_DAS_L     EQU $DD09
V_DAS_R     EQU $DD0A

G_SCORE     EQU $DD10       ; 2B (units of 10 pts)
G_LINES     EQU $DD12       ; Lines (Tetris) or Virus Left (Dr. Mario)
G_LEVEL     EQU $DD13
G_DROP_TMR  EQU $DD14
G_DROP_SPD  EQU $DD15
G_DIRTY     EQU $DD16       ; 1 = rebuild & blit full 768B PNT
HUD_DIRTY   EQU $DD17

; Active Piece / Capsule
P_TYPE      EQU $DD18
P_NEXT      EQU $DD19
P_NEXT2     EQU $DD1A
P_COL2      EQU $DD1B
P_ROT       EQU $DD1C
P_X         EQU $DD1D
P_Y         EQU $DD1E
P_GHOST_Y   EQU $DD1F

; PSG
SFX_TMR     EQU $DD24
SFX_TYPE    EQU $DD25
BGM_TMR     EQU $DD26
BGM_IDX     EQU $DD27

; 16-Byte Zero-Drop Typewriter Log (in Side Panel canvas!)
TW_ACTIVE   EQU $DD28
TW_IDX      EQU $DD29
TW_X        EQU $DD2A       ; panel-space X (0..159)
TW_Y        EQU $DD2B       ; panel-space Y (0..191)
TW_TMR      EQU $DD2C
LOG_BUF_0   EQU $DD30       ; 36B
LOG_BUF_1   EQU $DD54       ; 36B
LOG_BUF_2   EQU $DD78       ; 36B

TMP_0       EQU $DE00
TMP_1       EQU $DE01
TMP_2       EQU $DE02
TMP_3       EQU $DE03
TMP_4       EQU $DE04
TMP_5       EQU $DE05
NUM_STR     EQU $DE10
"""

COMMON_SUBS = """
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

; Blit full 32x24 (768B) PNT buffer to VRAM_PNT ($1800)
BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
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

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_D), A
    LD (V_KEY_ROT), A
    LD (V_KEY_DRP), A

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
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_ROT), A
.nu:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ROT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ROT), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_DRP), A
.nx:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 5
    JR Z, .jd
    CP 1
    JR Z, .ju
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_ROT), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ROT), A
    RET

; ============================================================================
; 3-BANK SIDE-PANEL BITMAP CANVAS (160x192px = 20 cols x 24 rows, tiles 32..191)
; RAM_PGT_MIR ($C000/$C800/$D000) maps 1:1 to VRAM_PGT0/1/2 ($0000/$0800/$1000)
; ============================================================================

; Compute RAM address for (B = panel_x 0..159, C = panel_y 0..191) -> HL
; tile_id = 32 + ((C>>3)&7)*20 + (B>>3), line = C&7, bank = C>>6
SIDE_CALC_ADDR:
    ; row_in_bank = (C >> 3) & 7
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    ; row_in_bank * 20 = row*16 + row*4
    ADD A, A                ; *2
    ADD A, A                ; *4
    LD E, A
    ADD A, A                ; *8
    ADD A, A                ; *16
    ADD A, E                ; *20 (0..140)
    ADD A, 32               ; +32 (32..172)
    LD E, A
    ; tile_col = B >> 3 (0..19)
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
    ADD A, E                ; tile_id (32..191)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8 ($0100..$05F8)
    LD A, C
    AND 7
    OR L
    LD L, A                 ; + line_in_tile
    ; Add bank base: $C000 + (C >> 6) * $0800
    LD A, C
    AND $C0
    RRCA
    RRCA
    RRCA                    ; (C>>6) * 8 = 0, 8, or 16 ($00, $08, $10)
    ADD A, RAM_PGT_MIR / 256
    ADD A, H
    LD H, A
    RET

; Clear side-panel RAM mirror (all 3 banks, tiles 32..191 = 1280B per bank)
SIDE_CLEAR_ALL:
    LD HL, RAM_PGT_MIR + $0100
    LD DE, RAM_PGT_MIR + $0101
    LD BC, 1279
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $0900
    LD DE, RAM_PGT_MIR + $0901
    LD BC, 1279
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $1100
    LD DE, RAM_PGT_MIR + $1101
    LD BC, 1279
    LD (HL), 0
    LDIR
    RET

; Upload all 3 banks of side-panel PGT (tiles 32..191 = 1280B each)
SIDE_UPLOAD_ALL:
    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

; Upload 1 bank (A = 0, 1, or 2) of side-panel PGT (tiles 32..191 = 5x256B = 1280B)
SIDE_UPLOAD_BANK:
    ADD A, A
    ADD A, A
    ADD A, A                ; bank * 8 ($00, $08, $10)
    LD D, A
    INC A                   ; +$01 ($01, $09, $11) -> VRAM_H
    LD H, A
    LD L, 0
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, (RAM_PGT_MIR / 256) + 1
    LD H, A
    LD L, 0
    LD C, VDP_DATA
    LD D, 5                 ; 5 * 256 = 1280 bytes
.ub_lp:
    LD B, 0
    OTIR
    DEC D
    JR NZ, .ub_lp
    EI
    RET

; Clear rectangular strip in side-panel canvas:
; B = start_tile_col (0..19), D = num_tile_cols, C = start_y (0..191), E = height_px
SIDE_CLEAR_RECT:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A                ; start_x = start_tile_col * 8
    LD B, A
.scr_y:
    PUSH BC
    PUSH DE
    CALL SIDE_CALC_ADDR     ; HL = first tile at (B, C)
    LD B, D                 ; num_tile_cols
    LD DE, 8
.scr_x:
    LD (HL), 0
    ADD HL, DE
    DJNZ .scr_x
    POP DE
    POP BC
    INC C
    DEC E
    JR NZ, .scr_y
    RET

; Draw horizontal 1px line in side-panel canvas:
; B = start_tile_col (0..19), D = num_tile_cols, C = y (0..191), A = byte pattern ($FF)
SIDE_DRAW_HLINE:
    LD (TMP_5), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
    LD A, (TMP_5)
.shl_lp:
    LD (HL), A
    ADD HL, DE
    DJNZ .shl_lp
    RET

; Set VRAM PCT color for a tile row segment:
; A = row (0..23), B = start_tile_col (0..19), D = num_tile_cols, E = color_byte ($F1, etc.)
SIDE_SET_ROW_COL:
    PUSH DE
    PUSH BC
    ; bank = A >> 3, row_in_bank = A & 7
    LD C, A
    AND 7
    ADD A, A
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, L                ; row_in_bank * 20
    ADD A, 32
    POP BC
    ADD A, B                ; first tile_id
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8
    LD A, C
    AND $18                 ; bank * 8 ($00, $08, $10)
    ADD A, VRAM_PCT0 / 256
    ADD A, H
    LD H, A                 ; HL = VRAM PCT address
    POP DE                  ; D = count, E = color
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD B, 0                 ; BC = count * 8 bytes
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

; Draw null-terminated string HL at panel-space (B = x 0..159, C = y 0..191)
SIDE_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SIDE_PLOT_CHAR
    POP HL
    INC HL
    JR SIDE_DRAW_STR

; Plot 1 proportional slim-font char A at panel-space (B = x 0..159, C = y 0..191)
; Advances B by glyph_width + 1
SIDE_PLOT_CHAR:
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
    LD (TMP_2), A           ; glyph width
    INC HL
    LD A, B
    CP 154
    JR NC, .sd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A           ; bit shift 0..7
    LD D, 6                 ; 6 rows tall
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
    PUSH HL                 ; D=left byte, E=right byte
    CALL SIDE_CALC_ADDR     ; HL = RAM_PGT_MIR addr for (B, C)
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 152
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

; 16-Byte Zero-Drop Typewriter Tick (writes 1 char / 2 frames into Bank 2 side panel)
LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 36
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 36
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 35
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

; Upload 16 bytes (2 tiles) at (B = x_px, C = y_px_aligned_8) from RAM_PGT_MIR to VRAM
SIDE_UPLOAD_16B:
    LD A, B
    AND $F8
    LD B, A
    LD A, C
    AND $F8
    LD C, A
    CALL SIDE_CALC_ADDR     ; HL = RAM addr (tile-aligned)
    PUSH HL
    LD A, H
    SUB RAM_PGT_MIR / 256
    LD H, A                 ; HL = VRAM addr
    DI
    CALL VDP_SET_WR
    POP HL
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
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

FMT_DEC3:
    LD B, '0'
.f3h: CP 100
    JR C, .f3t
    SUB 100
    INC B
    JR .f3h
.f3t:
    LD C, '0'
.f3t2: CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t2
.f3o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), C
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
    LD A, 8
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

PSG_UPDATE:
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND $0F
    JR NZ, .bd
    LD A, (BGM_IDX)
    INC A
    AND 7
    LD (BGM_IDX), A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 5
    CALL PSG_OUT
    JR .su
.bd:
    CP 10
    JR NZ, .su
    LD A, 8
    LD E, 0
    CALL PSG_OUT
.su:
    LD A, (SFX_TMR)
    OR A
    JR Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 3
    JR Z, .s3
    LD A, 4
    LD E, $60
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $38
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $28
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

BGM_NOTES:
    DB $A0, $7E, $8E, $97, $8E, $7E, $AA, $97
"""

# ============================================================================
# 1. TETRIS SIDE-PANEL EDITION (Centered 10x20 Well + Balanced L/R 80px Panels)
# ============================================================================
def make_tetris_side_z80():
    SHAPES = [
        [[(0,1),(1,1),(2,1),(3,1)], [(2,0),(2,1),(2,2),(2,3)], [(0,2),(1,2),(2,2),(3,2)], [(1,0),(1,1),(1,2),(1,3)]],
        [[(1,0),(2,0),(1,1),(2,1)]]*4,
        [[(1,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(2,1),(1,2)], [(0,1),(1,1),(2,1),(1,2)], [(1,0),(0,1),(1,1),(1,2)]],
        [[(1,0),(2,0),(0,1),(1,1)], [(1,0),(1,1),(2,1),(2,2)], [(1,1),(2,1),(0,2),(1,2)], [(0,0),(0,1),(1,1),(1,2)]],
        [[(0,0),(1,0),(1,1),(2,1)], [(2,0),(1,1),(2,1),(1,2)], [(0,1),(1,1),(1,2),(2,2)], [(1,0),(0,1),(1,1),(0,2)]],
        [[(0,0),(0,1),(1,1),(2,1)], [(1,0),(2,0),(1,1),(1,2)], [(0,1),(1,1),(2,1),(2,2)], [(1,0),(1,1),(0,2),(1,2)]],
        [[(2,0),(0,1),(1,1),(2,1)], [(1,0),(1,1),(1,2),(2,2)], [(0,1),(1,1),(2,1),(0,2)], [(0,0),(1,0),(1,1),(1,2)]],
    ]
    shape_asm = "\n".join(
        "    DB " + ",".join(f"{x},{y}" for x, y in cells)
        for rots in SHAPES for cells in rots
    )
    return f"""; PJ06 TETRIS 8x8 SIDE-PANEL EDITION (Centered 10x20 + Balanced L/R Panels)
{COMMON_HEADER}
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
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    ; Load playfield tiles 0..31 (256 bytes) into ALL 3 BANKS!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL TET_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL TET_RENDER_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:
    CALL TET_LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL TET_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL TET_UPDATE
    CALL PSG_UPDATE
    JP MAIN_LOOP

TET_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 199              ; 10x20 = 200 cells!
    LD (HL), 0
    LDIR
    LD A, $53
    LD (V_RNG), A
    LD A, 1
    LD (G_LEVEL), A
    LD A, 36
    LD (G_DROP_SPD), A
    CALL NEXT_RNG
    CALL MOD7
    LD (P_NEXT), A
    CALL TET_SPAWN

    CALL TET_INIT_SIDE_PANELS
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    LD HL, MSG_B1
    CALL TET_LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL TET_LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL TET_LOG_PUSH
    RET

; Setup Balanced Left (cols 0..9 -> panel x 0..79) & Right (cols 22..31 -> panel x 80..159)
TET_INIT_SIDE_PANELS:
    CALL SIDE_CLEAR_ALL
    ; Default gray ($E1) for all side panel tiles 32..191 in all 3 banks
    LD A, $E1
    LD HL, VRAM_PCT0 + 256
    LD BC, 1280
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    EI

    ; Accent Colors:
    ; Row 1: Left title White ($F1), Right badge Cyan ($71)
    LD A, 1
    LD B, 0
    LD D, 10
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 1
    LD B, 10
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 2: Left subtitle Cyan ($71)
    LD A, 2
    LD B, 0
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 4, 7, 10: Left labels Cyan ($71)
    LD A, 4
    LD B, 0
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 7
    LD B, 0
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 10
    LD B, 0
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 5, 8, 11: Left numeric values Yellow ($B1)
    LD A, 5
    LD B, 0
    LD D, 10
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 8
    LD B, 0
    LD D, 10
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD B, 0
    LD D, 10
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    ; Row 3 Right: NEXT label Yellow ($B1)
    LD A, 3
    LD B, 10
    LD D, 10
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    ; Row 12 Right: LOG header Cyan ($71)
    LD A, 12
    LD B, 10
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 15 Left: CONTROLS header Cyan ($71)
    LD A, 15
    LD B, 0
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 19 Right: Active typewriter line White ($F1)
    LD A, 19
    LD B, 10
    LD D, 10
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 18
    LD B, 10
    LD D, 10
    LD E, $F1
    CALL SIDE_SET_ROW_COL

    ; Decorative horizontal divider lines
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 24
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 8
    LD C, 112
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 11
    LD D, 8
    LD C, 20
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 11
    LD D, 8
    LD C, 106
    CALL SIDE_DRAW_HLINE

    ; Static Left Panel Strings (panel x 8..78)
    LD HL, STR_TITLE
    LD B, 8
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_SUB
    LD B, 8
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
    LD B, 8
    LD C, 33
    CALL SIDE_DRAW_STR
    LD HL, STR_LINES
    LD B, 8
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_LEVEL
    LD B, 8
    LD C, 81
    CALL SIDE_DRAW_STR

    LD HL, STR_CTRL
    LD B, 8
    LD C, 121
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 8
    LD C, 133
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 8
    LD C, 143
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 8
    LD C, 153
    CALL SIDE_DRAW_STR
    LD HL, STR_K4
    LD B, 8
    LD C, 163
    CALL SIDE_DRAW_STR

    ; Static Right Panel Strings (panel x 88..158)
    LD HL, STR_BADGE
    LD B, 88
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_NEXT
    LD B, 88
    LD C, 25
    CALL SIDE_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 88
    LD C, 97
    CALL SIDE_DRAW_STR

    CALL SIDE_UPLOAD_ALL
    RET

TET_DRAW_HUD_STATS:
    ; Clear Score (y=40..47), Lines (y=64..71), Level (y=88..95) in Left Panel (cols 1..8)
    LD B, 1
    LD D, 8
    LD C, 40
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 1
    LD D, 8
    LD C, 64
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 1
    LD D, 8
    LD C, 88
    LD E, 8
    CALL SIDE_CLEAR_RECT

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 12
    LD C, 41
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 27
    LD C, 41
    CALL SIDE_DRAW_STR

    LD A, (G_LINES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 12
    LD C, 65
    CALL SIDE_DRAW_STR

    LD A, (G_LEVEL)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 12
    LD C, 89
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    RET

; Right Panel Compact 3-Line Log (panel x=84..156, y=114, 128, 144 -> rows 14, 16, 18)
TET_LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 10
    LD D, 10
    LD C, 112
    LD E, 48
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 84
    LD C, 114
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 84
    LD C, 130
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 84
    LD C, 145
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

TET_LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD B, 10
    LD D, 10
    LD C, 112
    LD E, 48
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 84
    LD C, 114
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 84
    LD C, 130
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 84
    LD (TW_X), A
    LD A, 145
    LD (TW_Y), A
    RET

TET_LOG_TICK:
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
    LD A, (TW_Y)
    LD C, A
    POP AF
    PUSH AF
    CALL SIDE_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE_UPLOAD_16B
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

MOD7:
    CP 7
    RET C
    SUB 7
    JR MOD7

TET_SPAWN:
    LD A, (P_NEXT)
    LD (P_TYPE), A
    CALL NEXT_RNG
    CALL MOD7
    LD (P_NEXT), A
    XOR A
    LD (P_ROT), A
    LD (P_Y), A
    LD A, 3
    LD (P_X), A
    CALL TET_CHECK_FIT
    JR Z, .sp_ok
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 199
    LD (HL), 0
    LDIR
    LD HL, MSG_RESET
    CALL TET_LOG_PUSH
.sp_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

TET_UPDATE:
    LD A, (V_KEY_ROT)
    LD B, A
    LD A, (V_KEY_ROT_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ROT_O), A
    LD A, C
    OR A
    JR Z, .chk_drp
    LD A, (P_ROT)
    LD B, A
    INC A
    AND 3
    LD (P_ROT), A
    CALL TET_CHECK_FIT
    JR Z, .rot_ok
    LD A, B
    LD (P_ROT), A
    JR .chk_drp
.rot_ok:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.chk_drp:
    LD A, (V_KEY_DRP)
    LD B, A
    LD A, (V_KEY_DRP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_DRP_O), A
    LD A, C
    OR A
    JR Z, .chk_lr
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .hd_lp
    LD HL, P_Y
    DEC (HL)
    CALL TET_LOCK_AND_CLEAR
    RET

.chk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .nl
    LD HL, V_DAS_L
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mv_l
    CP 8
    JR C, .chk_r
    AND 3
    JR NZ, .chk_r
.mv_l:
    LD HL, P_X
    DEC (HL)
    CALL TET_CHECK_FIT
    JR Z, .ml_ok
    LD HL, P_X
    INC (HL)
    JR .chk_r
.ml_ok:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_r
.nl:
    XOR A
    LD (V_DAS_L), A

.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .nr
    LD HL, V_DAS_R
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .mv_r
    CP 8
    JR C, .chk_grav
    AND 3
    JR NZ, .chk_grav
.mv_r:
    LD HL, P_X
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .mr_ok
    LD HL, P_X
    DEC (HL)
    JR .chk_grav
.mr_ok:
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_grav
.nr:
    XOR A
    LD (V_DAS_R), A

.chk_grav:
    LD HL, G_DROP_TMR
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_DROP_SPD)
    JR Z, .cg_c
    LD A, 3
.cg_c:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .gr_ok
    LD HL, P_Y
    DEC (HL)
    CALL TET_LOCK_AND_CLEAR
    RET
.gr_ok:
    LD A, 1
    LD (G_DIRTY), A
    RET

GET_SHAPE_IX:
    LD A, (P_TYPE)
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (P_ROT)
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, TET_SHAPES
    ADD HL, DE
    PUSH HL
    POP IX
    RET

; 10x20 board check (rows 0..19)
TET_CHECK_FIT:
    CALL GET_SHAPE_IX
    LD B, 4
.cf_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    CP 10
    JR NC, .cf_no
    LD C, A
    LD A, (P_Y)
    ADD A, (IX+1)
    CP 20                   ; Full 20-row standard Tetris well!
    JR NC, .cf_no
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D                ; row*10 (0..190)
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .cf_no
    INC IX
    INC IX
    DJNZ .cf_lp
    XOR A
    RET
.cf_no:
    OR 1
    RET

TET_LOCK_AND_CLEAR:
    CALL GET_SHAPE_IX
    LD A, (P_TYPE)
    ADD A, 3
    LD (TMP_0), A
    LD B, 4
.lk_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    LD C, A
    LD A, (P_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .lk_lp

    XOR A
    LD (TMP_1), A
    LD D, 19                ; bottom row 19
.cl_row:
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    LD B, 10
.cl_chk:
    LD A, (HL)
    OR A
    JR Z, .cl_next
    INC HL
    DJNZ .cl_chk
    LD HL, TMP_1
    INC (HL)
    LD A, D
    OR A
    JR Z, .cl_top0
    LD E, A
.sh_row:
    PUSH BC
    PUSH DE
    LD A, E
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD D, RAM_BOARD / 256
    SUB 10
    LD L, A
    LD H, RAM_BOARD / 256
    LD BC, 10
    LDIR
    POP DE
    POP BC
    DEC E
    JR NZ, .sh_row
.cl_top0:
    LD HL, RAM_BOARD
    LD B, 10
.z0: LD (HL), 0
    INC HL
    DJNZ .z0
    JR .cl_row
.cl_next:
    LD A, D
    OR A
    JR Z, .cl_done
    DEC D
    JR .cl_row

.cl_done:
    LD A, (TMP_1)
    OR A
    JR Z, .no_clr
    LD B, A
    LD A, (G_LINES)
    ADD A, B
    LD (G_LINES), A
    LD HL, (G_SCORE)
    LD E, B
    LD D, 0
    SLA E
    SLA E
    SLA E
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, B
    CP 4
    LD HL, MSG_TETRIS
    JR Z, .cl_msg
    LD HL, MSG_LINE
.cl_msg:
    CALL TET_LOG_PUSH
    JR .do_sp
.no_clr:
    LD A, 2
    CALL PLAY_SFX
.do_sp:
    CALL TET_SPAWN
    RET

; Render Full 32x24 PNT Buffer:
; - Cols 0..9: Left Side Panel (tiles 32 + row_in_bank*20 + 0..9)
; - Cols 10..21: Center 10x20 Well (rows 2..21, walls col 10 & 21, floor row 22)
; - Cols 22..31: Right Side Panel (tiles 32 + row_in_bank*20 + 10..19) + NEXT box overlay
TET_RENDER_PNT:
    ; Fill Left (0..9) & Right (22..31) side-panel tile IDs across all 24 rows
    LD HL, RAM_PNT_BUF
    LD D, 0                 ; screen row 0..23
.fp_r:
    LD A, D
    AND 7                   ; row_in_bank 0..7
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E                ; row_in_bank * 20
    ADD A, 32               ; base tile_id
    ; Left 10 cols (0..9)
    LD B, 10
.fp_l:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fp_l
    ; Center 12 cols (10..21) = 0 initially
    PUSH AF
    XOR A
    LD B, 12
.fp_m:
    LD (HL), A
    INC HL
    DJNZ .fp_m
    POP AF
    ; Right 10 cols (22..31)
    LD B, 10
.fp_rt:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fp_rt
    INC D
    LD A, D
    CP 24
    JR C, .fp_r

    ; Draw Top Rim (row 1, cols 10 & 21) & Bottom Floor (row 22, cols 10..21)
    LD A, 2
    LD (RAM_PNT_BUF + 1*32 + 10), A
    LD (RAM_PNT_BUF + 1*32 + 21), A
    LD HL, RAM_PNT_BUF + 22*32 + 10
    LD B, 12
.flr:
    LD (HL), 2
    INC HL
    DJNZ .flr

    ; Draw 10x20 Well (screen rows 2..21, walls at col 10 & 21, cells at cols 11..20)
    LD HL, RAM_BOARD
    LD DE, RAM_PNT_BUF + 2*32 + 10
    LD B, 20
.rp_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 10
.rp_c:
    LD A, (HL)
    OR A
    JR NZ, .rp_blk
    LD A, 1
.rp_blk:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .rp_c
    LD A, 2
    LD (DE), A
    EX DE, HL
    LD BC, 21
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .rp_r

    ; Compute Ghost Piece Y
    LD A, (P_Y)
    PUSH AF
.gh_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .gh_lp
    LD HL, P_Y
    DEC (HL)
    LD A, (HL)
    LD (P_GHOST_Y), A
    POP AF
    LD (P_Y), A

    ; Draw Ghost Piece (tile 10)
    LD A, (P_GHOST_Y)
    LD (TMP_4), A
    LD A, 10
    CALL TET_STAMP_PIECE

    ; Draw Active Piece
    LD A, (P_Y)
    LD (TMP_4), A
    LD A, (P_TYPE)
    ADD A, 3
    CALL TET_STAMP_PIECE

    ; Overlay NEXT Preview Box in Right Panel (cols 23..28, rows 4..9)
    LD HL, RAM_PNT_BUF + 4*32 + 23
    LD (HL), 13
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 14
    LD B, 4
    LD HL, RAM_PNT_BUF + 5*32 + 23
.nb_v:
    LD (HL), 12
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 12
    LD DE, 27
    ADD HL, DE
    DJNZ .nb_v
    LD HL, RAM_PNT_BUF + 9*32 + 23
    LD (HL), 15
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 16

    ; Stamp NEXT Piece inside preview box (col 24, row 5)
    LD A, (P_NEXT)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, TET_SHAPES
    ADD HL, DE
    PUSH HL
    POP IX
    LD A, (P_NEXT)
    ADD A, 3
    LD (TMP_0), A
    LD B, 4
.nx_lp:
    LD A, (IX+1)
    ADD A, 5
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (IX+0)
    ADD A, 24
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .nx_lp
    RET

; Stamp current piece at (P_X, TMP_4) into screen row TMP_4+2, col P_X+11
TET_STAMP_PIECE:
    LD (TMP_0), A
    CALL GET_SHAPE_IX
    LD B, 4
.st_lp:
    LD A, (TMP_4)
    ADD A, (IX+1)
    CP 20
    JR NC, .st_n
    ADD A, 2                ; well starts at screen row 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (P_X)
    ADD A, (IX+0)
    ADD A, 11
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
.st_n:
    INC IX
    INC IX
    DJNZ .st_lp
    RET

{COMMON_SUBS}

STR_TITLE:  DB "TETRIS 8X8", 0
STR_SUB:    DB "10X20 FULL", 0
STR_BADGE:  DB "[60FPS]", 0
STR_SCORE:  DB "SCORE", 0
STR_LINES:  DB "LINES", 0
STR_LEVEL:  DB "LEVEL", 0
STR_ZERO:   DB "0", 0
STR_NEXT:   DB "NEXT PIECE", 0
STR_LOGHDR: DB "EVENT LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[L/R] MOVE", 0
STR_K2:     DB "[Z/U] ROT", 0
STR_K3:     DB "[D]   SOFT", 0
STR_K4:     DB "[X]   DROP", 0

MSG_B1:     DB "> 10X20 READY", 0
MSG_B2:     DB "> GHOST ON", 0
MSG_B3:     DB "> GO TETRIS!", 0
MSG_LINE:   DB "> LINE CLEAR!", 0
MSG_TETRIS: DB "> TETRIS!!", 0
MSG_RESET:  DB "> BOARD RESET", 0

TET_SHAPES:
{shape_asm}

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/puzzle_assets/tet_pgt.bin"
DATA_PCT:
    INCBIN "build/puzzle_assets/tet_pct.bin"
"""

# ============================================================================
# 2. DR. MARIO SIDE-PANEL EDITION (Left-Aligned 8x16 Bottle + Wide 160px Right Panel)
# ============================================================================
def make_drmario_side_z80():
    return f"""; PJ06 DR. MARIO 8x8 SIDE-PANEL EDITION (Left-Aligned 8x16 + Wide Right Panel)
{COMMON_HEADER}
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
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL DRM_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_DIRTY), A
    CALL DRM_RENDER_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:
    CALL DRM_LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL DRM_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL DRM_UPDATE
    CALL PSG_UPDATE
    JP MAIN_LOOP

MOD3:
    CP 3
    RET C
    SUB 3
    JR MOD3

DRM_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $7D
    LD (V_RNG), A
    LD A, 1
    LD (G_LEVEL), A
    LD A, 34
    LD (G_DROP_SPD), A
    CALL DRM_SETUP_STAGE
    CALL DRM_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL DRM_LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL DRM_LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL DRM_LOG_PUSH
    RET

; Setup Wide Right Information Panel (screen cols 12..31 -> panel x 0..159, y 0..191)
DRM_INIT_SIDE_PANEL:
    CALL SIDE_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + 256
    LD BC, 1280
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + 256
    LD BC, 1280
    CALL VDP_FILLVM
    EI

    ; Row 1: Title White ($F1) + [60FPS] Cyan ($71)
    LD A, 1
    LD B, 0
    LD D, 13
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 1
    LD B, 13
    LD D, 7
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 3: SCORE / STAGE / VIRUS labels Cyan ($71)
    LD A, 3
    LD B, 0
    LD D, 20
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 4: Numeric values Yellow ($B1)
    LD A, 4
    LD B, 0
    LD D, 20
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    ; Row 7: NEXT CAPSULE & VIRUS TARGET labels Yellow ($B1)
    LD A, 7
    LD B, 0
    LD D, 20
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    ; Rows 9, 10, 11 right half: RED ($91), YELLOW ($B1), CYAN ($71) specimen labels
    LD A, 9
    LD B, 10
    LD D, 10
    LD E, $91
    CALL SIDE_SET_ROW_COL
    LD A, 10
    LD B, 10
    LD D, 10
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD B, 10
    LD D, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 14: LAB LOG header Cyan ($71)
    LD A, 14
    LD B, 0
    LD D, 20
    LD E, $71
    CALL SIDE_SET_ROW_COL
    ; Row 18: Active typewriter line White ($F1)
    LD A, 18
    LD B, 0
    LD D, 20
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    ; Row 21: Key guide Cyan ($71)
    LD A, 21
    LD B, 0
    LD D, 20
    LD E, $71
    CALL SIDE_SET_ROW_COL

    ; Dividers
    LD A, $FF
    LD B, 1
    LD D, 18
    LD C, 19
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 18
    LD C, 48
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 18
    LD C, 106
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 1
    LD D, 18
    LD C, 162
    CALL SIDE_DRAW_HLINE

    ; Static strings in Wide Right Panel (x = 8..152)
    LD HL, STR_TITLE
    LD B, 8
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_BADGE
    LD B, 108
    LD C, 9
    CALL SIDE_DRAW_STR

    LD HL, STR_SCORE
    LD B, 8
    LD C, 25
    CALL SIDE_DRAW_STR
    LD HL, STR_STAGE
    LD B, 64
    LD C, 25
    CALL SIDE_DRAW_STR
    LD HL, STR_VIRUS
    LD B, 112
    LD C, 25
    CALL SIDE_DRAW_STR

    LD HL, STR_NEXT
    LD B, 8
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_TARGET
    LD B, 80
    LD C, 57
    CALL SIDE_DRAW_STR

    ; Virus specimen text right next to colored virus BG tiles (col 22 -> panel col 10 -> x=88)
    LD HL, STR_VRED
    LD B, 92
    LD C, 73
    CALL SIDE_DRAW_STR
    LD HL, STR_VYEL
    LD B, 92
    LD C, 81
    CALL SIDE_DRAW_STR
    LD HL, STR_VCYN
    LD B, 92
    LD C, 89
    CALL SIDE_DRAW_STR

    LD HL, STR_LOGHDR
    LD B, 8
    LD C, 113
    CALL SIDE_DRAW_STR

    LD HL, STR_KEY1
    LD B, 8
    LD C, 169
    CALL SIDE_DRAW_STR
    LD HL, STR_KEY2
    LD B, 8
    LD C, 178
    CALL SIDE_DRAW_STR

    CALL SIDE_UPLOAD_ALL
    RET

DRM_DRAW_HUD_STATS:
    LD B, 1
    LD D, 18
    LD C, 32
    LD E, 8
    CALL SIDE_CLEAR_RECT

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 8
    LD C, 33
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 23
    LD C, 33
    CALL SIDE_DRAW_STR

    LD A, (G_LEVEL)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 64
    LD C, 33
    CALL SIDE_DRAW_STR

    LD A, (G_LINES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
    LD C, 33
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    RET

; 3-Line Typewriter Log inside Wide Right Panel (x=8..152, y=128, 136, 145 -> rows 16, 17, 18)
DRM_LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 1
    LD D, 18
    LD C, 126
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 127
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 136
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 8
    LD C, 145
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

DRM_LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD B, 1
    LD D, 18
    LD C, 126
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 127
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 136
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 8
    LD (TW_X), A
    LD A, 145
    LD (TW_Y), A
    RET

DRM_LOG_TICK:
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
    LD A, (TW_Y)
    LD C, A
    POP AF
    PUSH AF
    CALL SIDE_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE_UPLOAD_16B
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

DRM_SETUP_STAGE:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 127              ; 8x16 = 128 cells!
    LD (HL), 0
    LDIR
    LD A, (G_LEVEL)
    ADD A, A
    ADD A, 10               ; 12 viruses on Stage 1
    LD (G_LINES), A
    LD B, A
.sv_lp:
    PUSH BC
.sv_try:
    CALL NEXT_RNG
    AND 7
    LD C, A
    CALL NEXT_RNG
    AND 7
    ADD A, 8                ; rows 8..15
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .sv_try
    CALL NEXT_RNG
    CALL MOD3
    ADD A, 3
    LD (HL), A
    POP BC
    DJNZ .sv_lp

    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT), A
    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT2), A
    CALL DRM_SPAWN
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    RET

DRM_SPAWN:
    LD A, (P_NEXT)
    LD (P_TYPE), A
    LD A, (P_NEXT2)
    LD (P_COL2), A
    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT), A
    CALL NEXT_RNG
    CALL MOD3
    LD (P_NEXT2), A
    XOR A
    LD (P_ROT), A
    LD (P_Y), A
    LD A, 3
    LD (P_X), A
    CALL DRM_CHECK_FIT
    JR Z, .sp_o
    CALL DRM_SETUP_STAGE
    LD HL, MSG_RESET
    CALL DRM_LOG_PUSH
.sp_o:
    LD A, 1
    LD (G_DIRTY), A
    RET

; 8x16 bottle check (rows 0..15)
DRM_CHECK_FIT:
    LD A, (P_X)
    CP 8
    JR NC, .dc_no
    LD B, A
    LD A, (P_Y)
    CP 16
    JR NC, .dc_no
    CALL DRM_CELL_FREE
    JR NZ, .dc_no
    LD A, (P_ROT)
    AND 1
    JR NZ, .dc_v
    LD A, (P_X)
    INC A
    CP 8
    JR NC, .dc_no
    LD B, A
    LD A, (P_Y)
    CALL DRM_CELL_FREE
    RET
.dc_v:
    LD A, (P_Y)
    OR A
    JR Z, .dc_ok
    DEC A
    LD B, A
    LD A, (P_X)
    LD C, A
    LD A, B
    LD B, C
    CALL DRM_CELL_FREE
    RET
.dc_ok:
    XOR A
    RET
.dc_no:
    OR 1
    RET

DRM_CELL_FREE:
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    RET

DRM_UPDATE:
    LD A, (V_KEY_ROT)
    LD B, A
    LD A, (V_KEY_ROT_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ROT_O), A
    LD A, C
    OR A
    JR Z, .d_drp
    LD A, (P_ROT)
    LD B, A
    INC A
    AND 3
    LD (P_ROT), A
    CALL DRM_CHECK_FIT
    JR Z, .dr_ok
    LD A, B
    LD (P_ROT), A
    JR .d_drp
.dr_ok:
    LD A, (P_ROT)
    AND 1
    JR NZ, .dr_snd
    LD A, (P_TYPE)
    LD B, A
    LD A, (P_COL2)
    LD (P_TYPE), A
    LD A, B
    LD (P_COL2), A
.dr_snd:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX

.d_drp:
    LD A, (V_KEY_DRP)
    LD B, A
    LD A, (V_KEY_DRP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_DRP_O), A
    LD A, C
    OR A
    JR Z, .d_lr
.dhd:
    LD HL, P_Y
    INC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dhd
    LD HL, P_Y
    DEC (HL)
    CALL DRM_LOCK_AND_MATCH
    RET

.d_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .dnl
    LD HL, V_DAS_L
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .dml
    CP 8
    JR C, .dnr_c
    AND 3
    JR NZ, .dnr_c
.dml:
    LD HL, P_X
    DEC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dmlo
    LD HL, P_X
    INC (HL)
    JR .dnr_c
.dmlo:
    LD A, 1
    LD (G_DIRTY), A
    JR .dnr_c
.dnl:
    XOR A
    LD (V_DAS_L), A

.dnr_c:
    LD A, (V_KEY_R)
    OR A
    JR Z, .dnr
    LD HL, V_DAS_R
    LD A, (HL)
    INC (HL)
    OR A
    JR Z, .dmr
    CP 8
    JR C, .dgrav
    AND 3
    JR NZ, .dgrav
.dmr:
    LD HL, P_X
    INC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dmro
    LD HL, P_X
    DEC (HL)
    JR .dgrav
.dmro:
    LD A, 1
    LD (G_DIRTY), A
    JR .dgrav
.dnr:
    XOR A
    LD (V_DAS_R), A

.dgrav:
    LD HL, G_DROP_TMR
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_DROP_SPD)
    JR Z, .dg_c
    LD A, 3
.dg_c:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    CALL DRM_CHECK_FIT
    JR Z, .dg_o
    LD HL, P_Y
    DEC (HL)
    CALL DRM_LOCK_AND_MATCH
    RET
.dg_o:
    LD A, 1
    LD (G_DIRTY), A
    RET

DRM_LOCK_AND_MATCH:
    LD A, (P_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (P_X)
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (P_TYPE)
    ADD A, 6
    LD (HL), A

    LD A, (P_ROT)
    AND 1
    JR NZ, .lk_v
    INC HL
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A
    JR .match_loop
.lk_v:
    LD A, (P_Y)
    OR A
    JR Z, .match_loop
    LD A, L
    SUB 8
    LD L, A
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A

.match_loop:
    LD HL, RAM_MARK
    LD DE, RAM_MARK + 1
    LD BC, 127
    LD (HL), 0
    LDIR
    XOR A
    LD (TMP_0), A

    ; Horizontal 4-in-a-row (rows 0..15, cols 0..4)
    LD D, 0
.mh_r:
    LD E, 0
.mh_c:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    CALL GET_CELL_COL
    CP $FF
    JR Z, .mh_nc
    LD B, A
    INC L
    CALL GET_CELL_COL
    CP B
    JR NZ, .mh_nc
    INC L
    CALL GET_CELL_COL
    CP B
    JR NZ, .mh_nc
    INC L
    CALL GET_CELL_COL
    CP B
    JR NZ, .mh_nc
    LD H, RAM_MARK / 256
    LD (HL), 1
    DEC L
    LD (HL), 1
    DEC L
    LD (HL), 1
    DEC L
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.mh_nc:
    INC E
    LD A, E
    CP 5
    JR C, .mh_c
    INC D
    LD A, D
    CP 16
    JR C, .mh_r

    ; Vertical 4-in-a-row (rows 0..12, cols 0..7)
    LD D, 0
.mv_r:
    LD E, 0
.mv_c:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    CALL GET_CELL_COL
    CP $FF
    JR Z, .mv_nc
    LD B, A
    LD A, L
    ADD A, 8
    LD L, A
    CALL GET_CELL_COL
    CP B
    JR NZ, .mv_nc
    LD A, L
    ADD A, 8
    LD L, A
    CALL GET_CELL_COL
    CP B
    JR NZ, .mv_nc
    LD A, L
    ADD A, 8
    LD L, A
    CALL GET_CELL_COL
    CP B
    JR NZ, .mv_nc
    LD H, RAM_MARK / 256
    LD (HL), 1
    LD A, L
    SUB 8
    LD L, A
    LD (HL), 1
    SUB 8
    LD L, A
    LD (HL), 1
    SUB 8
    LD L, A
    LD (HL), 1
    LD A, 1
    LD (TMP_0), A
.mv_nc:
    INC E
    LD A, E
    CP 8
    JR C, .mv_c
    INC D
    LD A, D
    CP 13
    JR C, .mv_r

    LD A, (TMP_0)
    OR A
    JP Z, .match_done

    LD HL, RAM_BOARD
    LD DE, RAM_MARK
    LD B, 128
.clr_lp:
    LD A, (DE)
    OR A
    JR Z, .clr_n
    LD A, (HL)
    CP 6
    JR NC, .clr_cap
    LD A, (G_LINES)
    OR A
    JR Z, .clr_cap
    DEC A
    LD (G_LINES), A
.clr_cap:
    LD (HL), 0
.clr_n:
    INC HL
    INC DE
    DJNZ .clr_lp

.grav_pass:
    XOR A
    LD (TMP_1), A
    LD L, 119               ; row 14 col 7 down to 0
.gp_lp:
    LD H, RAM_BOARD / 256
    LD A, (HL)
    CP 6
    JR C, .gp_n
    LD B, A
    LD A, L
    ADD A, 8
    LD E, A
    LD D, RAM_BOARD / 256
    LD A, (DE)
    OR A
    JR NZ, .gp_n
    LD A, B
    LD (DE), A
    LD (HL), 0
    LD A, 1
    LD (TMP_1), A
.gp_n:
    LD A, L
    OR A
    JR Z, .gp_end
    DEC L
    JR .gp_lp
.gp_end:
    LD A, (TMP_1)
    OR A
    JR NZ, .grav_pass

    LD HL, (G_SCORE)
    LD DE, 20
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_MATCH
    CALL DRM_LOG_PUSH
    JP .match_loop

.match_done:
    LD A, (G_LINES)
    OR A
    JR NZ, .do_sp
    LD HL, G_LEVEL
    INC (HL)
    LD HL, MSG_CLEAR
    CALL DRM_LOG_PUSH
    CALL DRM_SETUP_STAGE
    RET
.do_sp:
    CALL DRM_SPAWN
    RET

GET_CELL_COL:
    LD A, (HL)
    OR A
    JR Z, .gc_e
    SUB 3
    CP 3
    RET C
    SUB 3
    RET
.gc_e:
    LD A, $FF
    RET

; Render Full 32x24 PNT Buffer:
; - Cols 0..11: Left-Aligned 8x16 Bottle (walls col 1 & 10, neck rows 2..3, bottle rows 5..20, floor row 21)
; - Cols 12..31: Wide 20-col (160px) Right Information Panel (tiles 32 + row_in_bank*20 + 0..19)
DRM_RENDER_PNT:
    LD HL, RAM_PNT_BUF
    LD D, 0
.fp_r:
    ; Left 12 cols = 0 initially
    XOR A
    LD B, 12
.fp_l:
    LD (HL), A
    INC HL
    DJNZ .fp_l
    ; Right 20 cols = side panel tiles 32..191
    LD A, D
    AND 7
    ADD A, A
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, 32
    LD B, 20
.fp_rt:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fp_rt
    INC D
    LD A, D
    CP 24
    JR C, .fp_r

    ; Bottle Neck (rows 2..3, cols 3 & 8; shoulders row 4 cols 1..3 & 8..10)
    LD A, 2
    LD (RAM_PNT_BUF + 2*32 + 3), A
    LD (RAM_PNT_BUF + 2*32 + 8), A
    LD (RAM_PNT_BUF + 3*32 + 3), A
    LD (RAM_PNT_BUF + 3*32 + 8), A
    LD (RAM_PNT_BUF + 4*32 + 1), A
    LD (RAM_PNT_BUF + 4*32 + 2), A
    LD (RAM_PNT_BUF + 4*32 + 3), A
    LD (RAM_PNT_BUF + 4*32 + 8), A
    LD (RAM_PNT_BUF + 4*32 + 9), A
    LD (RAM_PNT_BUF + 4*32 + 10), A

    ; Draw 8x16 Bottle (screen rows 5..20, walls at col 1 & 10, cells cols 2..9)
    LD HL, RAM_BOARD
    LD DE, RAM_PNT_BUF + 5*32 + 1
    LD B, 16
.dr_r:
    PUSH BC
    LD A, 2
    LD (DE), A
    INC DE
    LD B, 8
.dr_c:
    LD A, (HL)
    OR A
    JR NZ, .dr_v
    LD A, 1
.dr_v:
    LD (DE), A
    INC HL
    INC DE
    DJNZ .dr_c
    LD A, 2
    LD (DE), A
    EX DE, HL
    LD BC, 23
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .dr_r

    ; Bottle Bottom Floor (row 21, cols 1..10)
    LD HL, RAM_PNT_BUF + 21*32 + 1
    LD B, 10
.bfl:
    LD (HL), 2
    INC HL
    DJNZ .bfl

    ; Stamp Active 2-Segment Capsule (row = P_Y + 5, col = P_X + 2)
    LD A, (P_Y)
    ADD A, 5
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (P_X)
    ADD A, 2
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (P_TYPE)
    ADD A, 6
    LD (HL), A

    LD A, (P_ROT)
    AND 1
    JR NZ, .ds_v
    INC HL
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A
    JR .ds_overlay
.ds_v:
    LD DE, 32
    OR A
    SBC HL, DE
    LD A, (P_COL2)
    ADD A, 6
    LD (HL), A

.ds_overlay:
    ; Overlay NEXT Capsule Preview Box in Wide Right Panel (cols 13..18, rows 9..11)
    LD HL, RAM_PNT_BUF + 9*32 + 13
    LD (HL), 13
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 14
    LD HL, RAM_PNT_BUF + 10*32 + 13
    LD (HL), 12
    INC HL
    LD (HL), 0
    INC HL
    LD A, (P_NEXT)
    ADD A, 6
    LD (HL), A
    INC HL
    LD A, (P_NEXT2)
    ADD A, 6
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 12
    LD HL, RAM_PNT_BUF + 11*32 + 13
    LD (HL), 15
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), 16

    ; Overlay 3 Colored Virus Specimen Icons next to labels (col 22, rows 9, 10, 11)
    LD A, 3
    LD (RAM_PNT_BUF + 9*32 + 22), A
    LD A, 4
    LD (RAM_PNT_BUF + 10*32 + 22), A
    LD A, 5
    LD (RAM_PNT_BUF + 11*32 + 22), A
    RET

{COMMON_SUBS}

STR_TITLE:  DB "DR. NOVA 8X8", 0
STR_BADGE:  DB "[60FPS]", 0
STR_SCORE:  DB "SCORE", 0
STR_STAGE:  DB "STAGE", 0
STR_VIRUS:  DB "VIRUS", 0
STR_ZERO:   DB "0", 0
STR_NEXT:   DB "NEXT CAPSULE", 0
STR_TARGET: DB "TARGET VIRUS", 0
STR_VRED:   DB "RED VIRUS", 0
STR_VYEL:   DB "YEL VIRUS", 0
STR_VCYN:   DB "CYN VIRUS", 0
STR_LOGHDR: DB "CLINIC MESSAGE LOG", 0
STR_KEY1:   DB "[L/R]MOVE  [Z/UP]ROTATE", 0
STR_KEY2:   DB "[D]FAST    [X]HARD DROP", 0

MSG_B1:     DB "> 8X16 FULL BOTTLE READY.", 0
MSG_B2:     DB "> MATCH 4 SAME COLOR TO CLEAR!", 0
MSG_B3:     DB "> ERADICATE ALL 12 VIRUSES!", 0
MSG_MATCH:  DB "> 4-MATCH! VIRUS CLEARED +200!", 0
MSG_CLEAR:  DB "> ALL VIRUSES GONE! NEXT STAGE!", 0
MSG_RESET:  DB "> BOTTLE FULL! STAGE RESET.", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/puzzle_assets/drm_pgt.bin"
DATA_PCT:
    INCBIN "build/puzzle_assets/drm_pct.bin"
"""

def build_side_all():
    for fname, src in [("pj06_tetris_side.rom", make_tetris_side_z80()), ("pj06_drmario_side.rom", make_drmario_side_z80())]:
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f: f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f: f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_side_all()
