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
; RAM MEMORY MAP ($C000..$F37F, 13KB standard MSX1 / C-BIOS RAM)
; ============================================================================
TER_BMP     EQU $C000       ; 4096B ($C000..$CFFF): Pristine 1-bit 256x128 destructible terrain!
SCR_BMP     EQU $D000       ; 4096B ($D000..$DFFF): Composited live framebuffer (TER_BMP | Lemmings)!
TER_COL     EQU $E000       ; 512B  ($E000..$E1FF): 32x16 tile color attribute table!

; 20 Simultaneous Tiny 4x6px Lemmings (20 x 16B = 320B @ $E200..$E33F):
;   +0: state (0=OFF, 1=WALK, 2=FALL, 3=DIG, 4=BASH, 5=BLOCK, 6=BUILD, 7=BOMB)
;   +1: x     (left edge 4..248)
;   +2: y     (feet row 8..126; sprite spans y-5..y)
;   +3: dir   (0=RIGHT +1, 1=LEFT -1)
;   +4: anim  (0/1 walk/work frame toggle)
;   +5: ctr   (job step/countdown counter)
;   +6: fallh (continuous fall pixels; >=52 splats!)
;   +7: old_x ($FF=none)
;   +8: old_y
;   +9: drawn (1=currently composited in SCR_BMP/VRAM)
LEM_TBL     EQU $E200
MAX_LEMS    EQU 20

RAM_PNT     EQU $E400       ; 768B ($E400..$E6FF)

V_FRAME     EQU $E700
G_MODE      EQU $E702       ; 0=PLAY, 1=CLEAR, 2=FAILED
G_STAGE     EQU $E703       ; 0..2 (Stages 1..3)
G_FAST      EQU $E704       ; 0=1X (every 4 frames), 1=2X (every 2 frames)
SEL_JOB     EQU $E705       ; 0=DIG, 1=BSH, 2=BLK, 3=BLD, 4=BOM
CUR_X       EQU $E706       ; Crosshair center X (8..247)
CUR_Y       EQU $E707       ; Crosshair center Y (8..122)
HOVER_IDX   EQU $E708       ; $FF=none, else 0..19 hovered lemming!
HOVER_ST    EQU $E709       ; state of hovered lemming for HUD display!

STG_TOTAL   EQU $E710       ; total lemmings in stage (16..20)
STG_GOAL    EQU $E711       ; required saved count (10..12)
HATCH_X     EQU $E712
HATCH_Y     EQU $E713
EXIT_X      EQU $E714
EXIT_Y      EQU $E715

LEM_SPAWN   EQU $E716       ; remaining to spawn
LEM_OUT     EQU $E717       ; currently alive on playfield
LEM_IN      EQU $E718       ; safely rescued at exit!
SPAWN_TMR   EQU $E719       ; ticks until next lemming drops out of hatch

JOB_CNT     EQU $E720       ; 5 bytes: DIG, BSH, BLK, BLD, BOM remaining counts!

G_DIRTY     EQU $E728
SFX_TMR     EQU $E729
SFX_TYPE    EQU $E72A

K_L         EQU $E730
K_R         EQU $E731
K_U         EQU $E732
K_D         EQU $E733
K_A         EQU $E734       ; SPACE / Z (Assign Job / Next Stage)
K_B         EQU $E735       ; X (Cycle Job Skill)
K_S         EQU $E736       ; S (Toggle 1X / 2X Fast-Forward)
K_RKEY      EQU $E737       ; R (Restart Stage)
K_1         EQU $E738       ; 1..5 direct job select!
K_2         EQU $E739
K_3         EQU $E73A
K_4         EQU $E73B
K_5         EQU $E73C
OLD_A       EQU $E740
OLD_B       EQU $E741
OLD_S       EQU $E742
OLD_R       EQU $E743

TMP_0       EQU $E750
TMP_1       EQU $E751
TMP_2       EQU $E752
TMP_3       EQU $E753
TMP_4       EQU $E754
TMP_5       EQU $E755
TMP_6       EQU $E756
TMP_7       EQU $E757
NUM_STR     EQU $E760

ST_OFF      EQU 0
ST_WALK     EQU 1
ST_FALL     EQU 2
ST_DIG      EQU 3
ST_BASH     EQU 4
ST_BLOCK    EQU 5
ST_BUILD    EQU 6
ST_BOMB     EQU 7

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites!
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

    ; Load Bank 2 Command Dashboard PGT/PCT & 16x16 Cursor/Portal Sprites!
    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128              ; 4 x 32B 16x16 sprites
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $58
    LD (HL), 0
    LDIR

    XOR A
    LD (G_STAGE), A
    CALL LOAD_STAGE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    ; 1) 60fps Hardware Cursor + Exit Portal Sprite Update & HUD Refresh!
    DI
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_DASH_PNT
    CALL BLIT_PNT_FULL
.no_hud:
    EI

    ; 2) 60fps Precision Cursor & Job Selection Input
    CALL READ_INPUTS
    CALL HANDLE_INPUTS

    ; 3) Lemmings Simulation & BG 1px Software-Sprite Compositing Tick!
    ;    1X Speed = every 4 frames (15Hz authentic march); 2X Fast = every 2 frames (30Hz)!
    LD A, (G_MODE)
    OR A
    JR NZ, .sk_sim
    LD A, (G_FAST)
    OR A
    LD B, 3                 ; mask 3 -> every 4th frame
    JR Z, .tm_c
    LD B, 1                 ; mask 1 -> every 2nd frame (2X speed!)
.tm_c:
    LD A, (V_FRAME)
    AND B
    JR NZ, .sk_sim
    DI
    CALL STEP_LEMMINGS_TICK
    EI
.sk_sim:
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; STAGE LOADER: RASTERIZES DESTRUCTIBLE PIXEL TERRAIN INTO TER_BMP + SCR_BMP + VRAM!
; ============================================================================
LOAD_STAGE:
    DI
    XOR A
    LD (G_MODE), A
    LD (G_FAST), A
    LD (SEL_JOB), A
    LD (LEM_OUT), A
    LD (LEM_IN), A
    LD A, $FF
    LD (HOVER_IDX), A
    XOR A
    LD (HOVER_ST), A

    ; Clear TER_BMP (4KB), SCR_BMP (4KB), TER_COL (512B), LEM_TBL (320B)
    LD HL, TER_BMP
    LD DE, TER_BMP + 1
    LD BC, 4095
    LD (HL), 0
    LDIR
    LD HL, TER_COL
    LD DE, TER_COL + 1
    LD BC, 511
    LD (HL), $A1            ; default Sandstone color
    LDIR
    LD HL, LEM_TBL
    LD DE, LEM_TBL + 1
    LD BC, MAX_LEMS*16 - 1
    LD (HL), 0
    LDIR

    ; Look up stage descriptor pointer in STAGE_PTRS[G_STAGE]
    LD A, (G_STAGE)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, STAGE_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL               ; HL = stage descriptor!

    ; Header: total, goal, hatch_x, hatch_y, exit_x, exit_y, 5 job counts!
    LD A, (HL)
    INC HL
    LD (STG_TOTAL), A
    LD (LEM_SPAWN), A
    LD A, (HL)
    INC HL
    LD (STG_GOAL), A
    LD A, (HL)
    INC HL
    LD (HATCH_X), A
    LD (CUR_X), A
    LD A, (HL)
    INC HL
    LD (HATCH_Y), A
    ADD A, 16
    LD (CUR_Y), A
    LD A, (HL)
    INC HL
    LD (EXIT_X), A
    LD A, (HL)
    INC HL
    LD (EXIT_Y), A

    LD DE, JOB_CNT
    LD BC, 5
    LDIR

    ; Rasterize all stage terrain rectangles until terminator $FF!
    ; Each rect entry: DB x0, y0, w, h, color_byte, style (0=earth, 1=grass, 2=brick, 3=steel)
.st_rc:
    LD A, (HL)
    CP $FF
    JR Z, .st_hd
    LD (TMP_0), A           ; x0
    INC HL
    LD A, (HL)
    LD (TMP_1), A           ; y0
    INC HL
    LD A, (HL)
    LD (TMP_2), A           ; w
    INC HL
    LD A, (HL)
    LD (TMP_3), A           ; h
    INC HL
    LD A, (HL)
    LD (TMP_4), A           ; color byte ($A1, $31, $61, $E1)
    INC HL
    LD A, (HL)
    LD (TMP_5), A           ; style (0=solid/pebble, 1=solid grass, 2=brick, 3=steel)
    INC HL
    PUSH HL
    CALL RASTER_TER_RECT
    POP HL
    JR .st_rc

.st_hd:
    ; Draw iconic Metallic Entry Hatch Frame right above (HATCH_X, HATCH_Y)!
    LD A, (HATCH_X)
    SUB 6
    LD (TMP_0), A
    LD A, (HATCH_Y)
    SUB 10
    LD (TMP_1), A
    LD A, 16
    LD (TMP_2), A
    LD A, 4
    LD (TMP_3), A
    LD A, $E1               ; Metallic Gray hatch roof!
    LD (TMP_4), A
    LD A, 3
    LD (TMP_5), A
    CALL RASTER_TER_RECT
    ; Left & Right trapdoor jaw lips hanging down 3px!
    LD A, (HATCH_X)
    SUB 6
    LD (TMP_0), A
    LD A, (HATCH_Y)
    SUB 6
    LD (TMP_1), A
    LD A, 3
    LD (TMP_2), A
    LD A, 3
    LD (TMP_3), A
    CALL RASTER_TER_RECT
    LD A, (HATCH_X)
    ADD A, 7
    LD (TMP_0), A
    CALL RASTER_TER_RECT

    ; Copy pristine TER_BMP -> SCR_BMP (4096B)
    LD HL, TER_BMP
    LD DE, SCR_BMP
    LD BC, 4096
    LDIR

    ; Upload entire 256x128 Playfield PGT0..PGT1 & PCT0..PCT1 to VRAM!
    LD HL, TER_BMP
    LD DE, VRAM_PGT0
    LD BC, 4096
    CALL VDP_LDIRVM
    CALL UPLOAD_ALL_TER_COL

    ; Spawn first lemming immediately on next tick!
    LD A, 1
    LD (SPAWN_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    EI
    RET

; Rasterize rect (TMP_0=x0, TMP_1=y0, TMP_2=w, TMP_3=h, TMP_4=col, TMP_5=style) into TER_BMP + TER_COL!
RASTER_TER_RECT:
    LD A, (TMP_1)
    LD C, A                 ; y
    LD A, (TMP_3)
    LD E, A                 ; remaining h
.ry_lp:
    PUSH DE
    LD A, (TMP_0)
    LD B, A                 ; x
    LD A, (TMP_2)
    LD D, A                 ; remaining w
.rx_lp:
    PUSH DE
    PUSH BC
    ; Subtle interior texture (brick mortar / steel rivets) while keeping outer 2px 100% solid!
    LD A, (TMP_5)
    CP 2
    JR Z, .tx_brk
    CP 3
    JR Z, .tx_stl
    JR .tx_set
.tx_brk:
    ; Brick pattern: horizontal mortar every 4px, vertical mortar staggered!
    LD A, C
    AND 3
    JR Z, .tx_sp
    LD A, C
    AND 4
    LD E, A
    LD A, B
    ADD A, E
    AND 7
    JR Z, .tx_sp
    JR .tx_set
.tx_stl:
    ; Steel rivets: subtle dark corner dots inside 8x8 grid
    LD A, C
    AND 7
    CP 2
    JR Z, .st_c
    CP 5
    JR NZ, .tx_set
.st_c:
    LD A, B
    AND 7
    CP 2
    JR Z, .tx_sp
    CP 5
    JR Z, .tx_sp
    JR .tx_set
.tx_sp:
    ; Keep top 2px of rect 100% solid so walkers never dip into mortar!
    LD A, (TMP_1)
    ADD A, 2
    CP C
    JR NC, .tx_set
    POP BC
    POP DE
    JR .rx_nx
.tx_set:
    CALL SET_TER_PX_RAM
    POP BC
    POP DE
.rx_nx:
    INC B
    DEC D
    JR NZ, .rx_lp
    POP DE
    INC C
    DEC E
    JR NZ, .ry_lp
    RET

; Set pixel (B=x, C=y) in TER_BMP ($C000) and set its 8x8 tile color in TER_COL ($E000) = TMP_4!
SET_TER_PX_RAM:
    LD A, C
    CP 128
    RET NC
    ; Compute TER_BMP byte addr: H = $C0 + (y>>3), L = (x&$F8)|(y&7)
    SRL A
    SRL A
    SRL A
    LD D, A                 ; ty (0..15)
    ADD A, $C0
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    ; Bit mask from BIT_MASK[x & 7]
    LD A, B
    AND 7
    PUSH HL
    LD HL, BIT_MASK
    ADD A, L
    LD L, A
    JR NC, .bm1
    INC H
.bm1:
    LD A, (HL)
    POP HL
    OR (HL)
    LD (HL), A

    ; Set TER_COL[ty*32 + tx] = TMP_4 (don't overwrite Grass $31 with Earth $A1 unless Grass!)
    LD A, D
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; ty * 32
    LD A, B
    SRL A
    SRL A
    SRL A                   ; tx
    ADD A, L
    LD L, A
    LD DE, TER_COL
    ADD HL, DE
    LD A, (TMP_4)
    LD (HL), A
    RET

; Upload all 512 tiles of TER_COL -> VRAM_PCT0..VRAM_PCT1 (each tile byte repeated 8 scanlines!)
UPLOAD_ALL_TER_COL:
    LD HL, VRAM_PCT0
    CALL VDP_SET_WR
    LD HL, TER_COL
    LD DE, 512
.uc_lp:
    LD A, (HL)
    INC HL
    LD B, 8
.uc_8:
    OUT (VDP_DATA), A
    DJNZ .uc_8
    DEC DE
    LD A, D
    OR E
    JR NZ, .uc_lp
    RET

; ============================================================================
; LOW-LEVEL 1PX TERRAIN QUERY / CARVE / PLACE (FAST RAM + DIRECT VRAM SYNC!)
; ============================================================================
; Input: B=x (0..255), C=y (0..127). Returns Z=1 if AIR, NZ if SOLID terrain!
; Preserves BC, IX!
GET_TER_PX:
    PUSH DE
    LD A, C
    CP 128
    JR NC, .gt_air
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, BIT_MASK
    ADD HL, DE
    LD A, (HL)
    POP HL
    AND (HL)                ; Z=1 if air, NZ if solid!
    POP DE
    RET
.gt_air:
    XOR A                   ; Z=1
    POP DE
    RET

; Returns TER_COL byte for tile containing (B=x, C=y) in A! Preserves BC, IX!
GET_TER_COL_BC:
    LD A, C
    CP 128
    JR NC, .gc_0
    SRL A
    SRL A
    SRL A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    SRL A
    SRL A
    SRL A
    ADD A, L
    LD L, A
    LD DE, TER_COL
    ADD HL, DE
    LD A, (HL)
    RET
.gc_0:
    XOR A
    RET

; Clear 1 pixel (B=x, C=y) in TER_BMP, SCR_BMP, and VRAM_PGT (skips Steel $E1!)
; Preserves BC, IX!
CARVE_PX_BC:
    LD A, C
    CP 128
    RET NC
    CALL GET_TER_COL_BC
    CP $E1                  ; Indestructible Steel!
    RET Z
    LD A, C
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    ; Inverted mask = ~BIT_MASK[x & 7]
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, BIT_MASK
    ADD HL, DE
    LD A, (HL)
    CPL
    POP HL
    AND (HL)
    LD (HL), A              ; update TER_BMP!
    LD D, A
    SET 4, H                ; $D0xx = SCR_BMP!
    LD (HL), D
    LD A, H
    SUB $D0                 ; $00xx = VRAM_PGT!
    LD H, A
    CALL VDP_SET_WR
    LD A, D
    OUT (VDP_DATA), A
    RET

; Place 1 Golden Bridge pixel (B=x, C=y) into TER_BMP, TER_COL ($B1), SCR_BMP, VRAM_PGT & VRAM_PCT!
; Preserves BC, IX!
BUILD_PX_BC:
    LD A, C
    CP 128
    RET NC
    ; Update TER_COL[ty*32+tx] = $B1 (Warm Amber Golden Bridge!)
    LD A, C
    SRL A
    SRL A
    SRL A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    SRL A
    SRL A
    SRL A
    ADD A, L
    LD L, A
    LD DE, TER_COL
    ADD HL, DE
    LD (HL), $B1

    ; Set pixel in TER_BMP, SCR_BMP, VRAM_PGT, and color $B1 in VRAM_PCT!
    LD A, C
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, B
    AND 7
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, BIT_MASK
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR (HL)
    LD (HL), A              ; TER_BMP
    LD D, A
    SET 4, H                ; SCR_BMP
    LD (HL), D
    LD A, H
    SUB $D0                 ; VRAM_PGT
    LD H, A
    PUSH HL
    CALL VDP_SET_WR
    LD A, D
    OUT (VDP_DATA), A
    POP HL
    LD A, H
    ADD A, $20              ; VRAM_PCT
    LD H, A
    CALL VDP_SET_WR
    LD A, $B1
    OUT (VDP_DATA), A
    RET

; ============================================================================
; BG 1PX SOFTWARE-SPRITE COMPOSITOR (20 SIMULTANEOUS 3-COLOR 4x6px LEMMINGS!)
; ============================================================================
; Erase lemming IX at (IX+7=old_x, IX+8=old_y): restores 6 rows from TER_BMP -> SCR_BMP -> VRAM!
ERASE_LEM_IX:
    LD A, (IX+9)
    OR A
    RET Z
    XOR A
    LD (IX+9), A
    LD A, (IX+7)
    LD (TMP_0), A           ; old_x
    LD A, (IX+8)
    SUB 5                   ; top row y0 = old_y - 5
    LD (TMP_1), A
    LD B, 6                 ; 6 rows
.el_r:
    PUSH BC
    LD A, (TMP_1)
    CP 128
    JR NC, .el_nx
    LD C, A                 ; sy
    LD A, (TMP_0)
    LD B, A                 ; tx_left = old_x
    CALL RESTORE_TILE_ROW_BC
    ; If (old_x & 7) >= 5, sprite spanned into tile col (tx + 1)!
    LD A, (TMP_0)
    AND 7
    CP 5
    JR C, .el_nx
    LD A, (TMP_0)
    ADD A, 8
    JR C, .el_nx
    LD B, A
    LD A, (TMP_1)
    LD C, A
    CALL RESTORE_TILE_ROW_BC
.el_nx:
    LD HL, TMP_1
    INC (HL)
    POP BC
    DJNZ .el_r
    RET

; Restore 1 byte (8x1 strip) at (B=x, C=y): TER_BMP -> SCR_BMP -> VRAM_PGT, TER_COL -> VRAM_PCT!
RESTORE_TILE_ROW_BC:
    CALL GET_TER_COL_BC
    LD (TMP_6), A           ; terrain color byte
    LD A, C
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, (HL)              ; pristine terrain byte from TER_BMP!
    LD D, A
    SET 4, H                ; SCR_BMP
    LD (HL), D
    LD A, H
    SUB $D0                 ; VRAM_PGT
    LD H, A
    PUSH HL
    CALL VDP_SET_WR
    LD A, D
    OUT (VDP_DATA), A
    POP HL
    LD A, H
    ADD A, $20              ; VRAM_PCT
    LD H, A
    CALL VDP_SET_WR
    LD A, (TMP_6)
    OUT (VDP_DATA), A
    RET

; Draw lemming IX at (IX+1=x, IX+2=y) composited onto SCR_BMP -> VRAM_PGT + 3-color scanlines!
DRAW_LEM_IX:
    LD A, (IX+0)
    OR A
    RET Z
    ; 1) Pick 4x6 animation frame index (0..12) & Tunic Color!
    CP ST_FALL
    JR Z, .fr_fal
    CP ST_DIG
    JR Z, .fr_dig
    CP ST_BASH
    JR Z, .fr_bsh
    CP ST_BLOCK
    JR Z, .fr_blk
    CP ST_BUILD
    JR Z, .fr_bld
    CP ST_BOMB
    JR Z, .fr_bom
    ; WALK: dir*2 + anim -> 0..3, Tunic = Cyan $71
    LD A, (IX+3)
    ADD A, A
    ADD A, (IX+4)
    LD E, $71
    JR .fr_ok
.fr_fal:
    LD A, 4
    LD E, $71
    JR .fr_ok
.fr_dig:
    LD A, (IX+4)
    ADD A, 5
    LD E, $B1               ; Worker Amber tunic!
    JR .fr_ok
.fr_bsh:
    LD A, (IX+3)
    ADD A, 7
    LD E, $B1
    JR .fr_ok
.fr_blk:
    LD A, 9
    LD E, $81               ; Blocker Crimson tunic!
    JR .fr_ok
.fr_bld:
    LD A, (IX+3)
    ADD A, 10
    LD E, $B1
    JR .fr_ok
.fr_bom:
    LD A, 12
    LD A, (V_FRAME)
    AND 4
    LD E, $81
    JR Z, .fb_c
    LD E, $F1
.fb_c:
    LD A, 12
.fr_ok:
    LD (TMP_7), A           ; frame index
    LD A, E
    LD (TMP_4), A           ; tunic color byte!

    ; Frame pointer HL = DATA_LEM4X6 + frame_idx * 6
    LD A, (TMP_7)
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, A                ; *6
    LD E, A
    LD D, 0
    LD HL, DATA_LEM4X6
    ADD HL, DE              ; HL points to 6 sprite bytes!

    LD A, (IX+1)
    LD (IX+7), A            ; old_x = x
    LD (TMP_0), A           ; x
    LD A, (IX+2)
    LD (IX+8), A            ; old_y = y
    SUB 5
    LD (TMP_1), A           ; current sy = y - 5
    LD (IX+9), 1            ; drawn = 1

    LD B, 0                 ; row r = 0..5
.dl_r:
    PUSH BC
    PUSH HL
    LD A, (TMP_1)
    CP 128
    JR NC, .dl_nx

    ; Choose scanline color: r=0..1 -> $31 Bright Green Hair, r=2..4 -> Tunic, r=5 -> $F1 White Boots!
    LD A, B
    CP 2
    LD E, $31
    JR C, .dc_ok
    CP 5
    JR Z, .dc_bt
    LD A, (TMP_4)
    LD E, A
    JR .dc_ok
.dc_bt:
    LD E, $F1
.dc_ok:
    LD A, E
    LD (TMP_5), A           ; row PCT color!

    ; Shift 4-bit row mask (in high nibble of (HL)) right by (x & 7) into D (left byte) & E (right byte)!
    LD D, (HL)
    LD E, 0
    LD A, (TMP_0)
    AND 7
    JR Z, .sh_dn
    LD C, A
.sh_lp:
    SRL D
    RR E
    DEC C
    JR NZ, .sh_lp
.sh_dn:
    ; Composite D into left tile col (x, sy)
    LD A, D
    OR A
    JR Z, .dr_rt
    PUSH DE
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD A, D
    CALL OR_SCR_VRAM_BC
    POP DE
.dr_rt:
    ; Composite E into right tile col (x+8, sy) if non-zero
    LD A, E
    OR A
    JR Z, .dl_nx
    LD A, (TMP_0)
    ADD A, 8
    JR C, .dl_nx
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD A, E
    CALL OR_SCR_VRAM_BC

.dl_nx:
    LD HL, TMP_1
    INC (HL)
    POP HL
    INC HL
    POP BC
    INC B
    LD A, B
    CP 6
    JR C, .dl_r
    RET

; OR byte A into SCR_BMP(B=x, C=y) -> VRAM_PGT, and write color (TMP_5) -> VRAM_PCT!
OR_SCR_VRAM_BC:
    LD (TMP_6), A
    LD A, C
    SRL A
    SRL A
    SRL A
    ADD A, $D0              ; SCR_BMP!
    LD H, A
    LD A, B
    AND $F8
    LD L, A
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, (TMP_6)
    OR (HL)                 ; true pixel-perfect compositing over TER_BMP & other Lemmings!
    LD (HL), A
    LD D, A
    LD A, H
    SUB $D0                 ; VRAM_PGT!
    LD H, A
    PUSH HL
    CALL VDP_SET_WR
    LD A, D
    OUT (VDP_DATA), A
    POP HL
    LD A, H
    ADD A, $20              ; VRAM_PCT!
    LD H, A
    CALL VDP_SET_WR
    LD A, (TMP_5)
    OUT (VDP_DATA), A
    RET

; ============================================================================
; MAIN LEMMINGS SIMULATION TICK (ALL 20 TINY TROOPERS!)
; ============================================================================
STEP_LEMMINGS_TICK:
    ; 1) Spawn next Lemming from Entry Hatch when timer expires!
    LD A, (LEM_SPAWN)
    OR A
    JR Z, .sk_sp
    LD HL, SPAWN_TMR
    DEC (HL)
    JR NZ, .sk_sp
    LD (HL), 12             ; crisp regular marching parade spacing!
    CALL SPAWN_ONE_LEM
.sk_sp:

    ; 2) Erase ALL previously drawn Lemmings from SCR_BMP & VRAM (clean restore from TER_BMP!)
    LD IX, LEM_TBL
    LD B, MAX_LEMS
.er_all:
    PUSH BC
    CALL ERASE_LEM_IX
    LD DE, 16
    ADD IX, DE
    POP BC
    DJNZ .er_all

    ; 3) Update AI, Physics & Pixel Terrain Actions for ALL 20 Lemmings!
    LD IX, LEM_TBL
    LD B, MAX_LEMS
.up_all:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ua_nx
    CALL UPDATE_ONE_LEM_IX
.ua_nx:
    LD DE, 16
    ADD IX, DE
    POP BC
    DJNZ .up_all

    ; 4) Composite-Draw ALL active Lemmings onto SCR_BMP & VRAM!
    LD IX, LEM_TBL
    LD B, MAX_LEMS
.dr_all:
    PUSH BC
    CALL DRAW_LEM_IX
    LD DE, 16
    ADD IX, DE
    POP BC
    DJNZ .dr_all

    ; 5) Check Stage Clear / Failed condition when all lemmings have spawned & finished!
    LD A, (LEM_SPAWN)
    LD HL, LEM_OUT
    OR (HL)
    RET NZ                  ; Still active lemmings on stage!
    LD A, (LEM_IN)
    LD HL, STG_GOAL
    CP (HL)
    JR C, .st_fl
    LD A, 1                 ; STAGE CLEAR!!
    LD (G_MODE), A
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.st_fl:
    LD A, 2                 ; FAILED (press R or Z to retry!)
    LD (G_MODE), A
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

SPAWN_ONE_LEM:
    LD IX, LEM_TBL
    LD B, MAX_LEMS
.sp_f:
    LD A, (IX+0)
    OR A
    JR Z, .sp_ok
    LD DE, 16
    ADD IX, DE
    DJNZ .sp_f
    RET
.sp_ok:
    LD (IX+0), ST_FALL
    LD A, (HATCH_X)
    LD (IX+1), A
    LD A, (HATCH_Y)
    LD (IX+2), A
    LD (IX+3), 0            ; start marching RIGHT!
    LD (IX+4), 0
    LD (IX+5), 0
    LD (IX+6), 0
    LD (IX+7), $FF
    LD (IX+9), 0
    LD HL, LEM_SPAWN
    DEC (HL)
    LD HL, LEM_OUT
    INC (HL)
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; PER-LEMMING PHYSICS & 5-JOB STATE MACHINE (IX = lemming record)
; ============================================================================
UPDATE_ONE_LEM_IX:
    ; Toggle animation phase
    LD A, (IX+4)
    XOR 1
    LD (IX+4), A

    ; 1) Abyss Check (fell off bottom of 128px playfield!)
    LD A, (IX+2)
    CP 125
    JR C, .chk_ex
    LD (IX+0), ST_OFF
    LD HL, LEM_OUT
    DEC (HL)
    LD A, 6                 ; splat SFX
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.chk_ex:
    ; 2) Exit Portal Rescue Check (if grounded & within +-5px of Exit!)
    LD A, (IX+0)
    CP ST_FALL
    JR Z, .st_disp
    CP ST_BLOCK
    JR Z, .st_disp
    LD A, (EXIT_X)
    SUB (IX+1)
    JR NC, .ex1
    NEG
.ex1:
    CP 6
    JR NC, .st_disp
    LD A, (EXIT_Y)
    SUB (IX+2)
    JR NC, .ex2
    NEG
.ex2:
    CP 7
    JR NC, .st_disp
    ; RESCUED!!
    LD (IX+0), ST_OFF
    LD HL, LEM_OUT
    DEC (HL)
    LD HL, LEM_IN
    INC (HL)
    LD A, 4                 ; Cheerful rescue chime!
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.st_disp:
    LD A, (IX+0)
    CP ST_WALK
    JP Z, LEM_WALK
    CP ST_FALL
    JP Z, LEM_FALL
    CP ST_DIG
    JP Z, LEM_DIG
    CP ST_BASH
    JP Z, LEM_BASH
    CP ST_BLOCK
    JP Z, LEM_BLOCK
    CP ST_BUILD
    JP Z, LEM_BUILD
    CP ST_BOMB
    JP Z, LEM_BOMB
    RET

; Helper: check if feet supported at (IX+1 + 1..2, IX+2 + 1). Returns NZ if grounded, Z if air!
CHECK_FEET_IX:
    LD B, (IX+1)
    INC B
    LD C, (IX+2)
    INC C
    CALL GET_TER_PX
    RET NZ
    INC B
    CALL GET_TER_PX
    RET

; --- STATE 1: WALKER ---
LEM_WALK:
    CALL CHECK_FEET_IX
    JR NZ, .wk_gnd
    LD (IX+0), ST_FALL
    LD (IX+6), 0
    RET
.wk_gnd:
    ; Check Blocker bounce!
    CALL CHECK_BLOCKER_COLL
    ; Screen edge bounds
    LD A, (IX+3)
    OR A
    JR NZ, .wk_l
    LD A, (IX+1)
    CP 248
    JR NC, .wk_flp
    INC A
    LD E, A                 ; next x
    ADD A, 3                ; front edge x+3
    LD B, A
    JR .wk_stp
.wk_l:
    LD A, (IX+1)
    CP 5
    JR C, .wk_flp
    DEC A
    LD E, A                 ; next x
    LD B, A                 ; front edge x
.wk_stp:
    ; Step flat (y), up 1px (y-1), or up 2px (y-2) for smooth Builder stair climbing!
    LD C, (IX+2)
    CALL GET_TER_PX
    JR Z, .wk_ok0
    DEC C
    CALL GET_TER_PX
    JR Z, .wk_ok1
    DEC C
    CALL GET_TER_PX
    JR Z, .wk_ok2
.wk_flp:
    LD A, (IX+3)
    XOR 1
    LD (IX+3), A
    RET
.wk_ok2:
    DEC (IX+2)
.wk_ok1:
    DEC (IX+2)
.wk_ok0:
    LD (IX+1), E
    RET

; Bounce off any active BLOCKER lemming within +-4px!
CHECK_BLOCKER_COLL:
    LD IY, LEM_TBL
    LD B, MAX_LEMS
.cb_lp:
    LD A, (IY+0)
    CP ST_BLOCK
    JR NZ, .cb_nx
    LD A, (IY+2)
    SUB (IX+2)
    JR NC, .cby
    NEG
.cby:
    CP 5
    JR NC, .cb_nx
    LD A, (IX+3)
    OR A
    JR NZ, .cbl
    ; Walking RIGHT: bounce if blocker is 2..5px ahead (bx - x in 2..5)
    LD A, (IY+1)
    SUB (IX+1)
    CP 2
    JR C, .cb_nx
    CP 6
    JR NC, .cb_nx
    LD (IX+3), 1
    RET
.cbl:
    ; Walking LEFT: bounce if blocker is 2..5px left (x - bx in 2..5)
    LD A, (IX+1)
    SUB (IY+1)
    CP 2
    JR C, .cb_nx
    CP 6
    JR NC, .cb_nx
    LD (IX+3), 0
    RET
.cb_nx:
    LD DE, 16
    ADD IY, DE
    DJNZ .cb_lp
    RET

; --- STATE 2: FALLER (2px/tick gravity, splats if fallh >= 54px!) ---
LEM_FALL:
    LD B, 2
.fl_lp:
    PUSH BC
    CALL CHECK_FEET_IX
    JR NZ, .fl_lnd
    INC (IX+2)
    INC (IX+6)
    POP BC
    DJNZ .fl_lp
    RET
.fl_lnd:
    POP BC
    LD A, (IX+6)
    CP 54
    JR C, .fl_sf
    ; SPLAT!!
    LD (IX+0), ST_OFF
    LD HL, LEM_OUT
    DEC (HL)
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.fl_sf:
    LD (IX+0), ST_WALK
    LD (IX+6), 0
    RET

; --- STATE 3: DIGGER (Carves 6px-wide vertical shaft straight down; clangs off Steel $E1!) ---
LEM_DIG:
    LD A, (IX+4)
    OR A
    RET Z                   ; Dig 1px every 2 ticks for crisp digging rhythm!
    ; Check Steel directly under center feet!
    LD B, (IX+1)
    INC B
    LD C, (IX+2)
    INC C
    CALL GET_TER_COL_BC
    CP $E1
    JR Z, .dg_stl
    INC B
    CALL GET_TER_COL_BC
    CP $E1
    JR Z, .dg_stl

    ; Check if there is still solid earth in the 6px width below feet (x-1..x+4, y+1)!
    LD B, (IX+1)
    DEC B
    LD C, (IX+2)
    INC C
    LD D, 6
    LD E, 0                 ; solid count
.dg_ck:
    PUSH DE
    CALL GET_TER_PX
    POP DE
    JR Z, .dg_c2
    INC E
.dg_c2:
    INC B
    DEC D
    JR NZ, .dg_ck
    LD A, E
    OR A
    JR NZ, .dg_crv
    ; Broke cleanly out the bottom into open air!
    LD (IX+0), ST_FALL
    LD (IX+6), 0
    RET

.dg_crv:
    ; Carve 6px wide x 1px tall slice at y+1 AND y+2 (clean crisp shaft!)
    LD B, (IX+1)
    DEC B
    LD C, (IX+2)
    INC C
    LD D, 6
.dg_lp:
    PUSH DE
    CALL CARVE_PX_BC
    POP DE
    INC B
    DEC D
    JR NZ, .dg_lp
    INC (IX+2)              ; step down 1px into shaft!
    LD A, 2                 ; subtle crumble SFX
    CALL PLAY_SFX
    RET
.dg_stl:
    LD (IX+0), ST_WALK
    LD A, 7                 ; metallic steel clang!
    CALL PLAY_SFX
    RET

; --- STATE 4: BASHER (Carves 6px-tall horizontal tunnel forward; stops on open air or Steel $E1!) ---
LEM_BASH:
    CALL CHECK_FEET_IX
    JR NZ, .bs_g
    LD (IX+0), ST_FALL
    LD (IX+6), 0
    RET
.bs_g:
    LD A, (IX+4)
    OR A
    RET Z
    ; Determine front column X
    LD A, (IX+3)
    OR A
    JR NZ, .bs_fl
    LD A, (IX+1)
    ADD A, 4                ; front right
    LD B, A
    JR .bs_ck
.bs_fl:
    LD A, (IX+1)
    DEC A                   ; front left
    LD B, A
.bs_ck:
    ; Steel check at mid-body (front_x, y-2)
    LD A, (IX+2)
    SUB 2
    LD C, A
    CALL GET_TER_COL_BC
    CP $E1
    JR Z, .bs_stl

    ; Scan 2 columns ahead (height 6px: y-5..y) for solid rock!
    LD C, (IX+2)
    LD D, 6
    LD E, 0
.bs_sc:
    PUSH DE
    CALL GET_TER_PX
    POP DE
    JR Z, .bs_s2
    INC E
.bs_s2:
    DEC C
    DEC D
    JR NZ, .bs_sc
    LD A, E
    OR A
    JR NZ, .bs_crv
    ; Emerged cleanly into open space!
    LD (IX+0), ST_WALK
    RET

.bs_crv:
    ; Carve 6px-tall vertical slice at front column B (and 1px ahead for crisp speed!)
    LD C, (IX+2)
    LD D, 6
.bs_c1:
    PUSH DE
    CALL CARVE_PX_BC
    POP DE
    DEC C
    DEC D
    JR NZ, .bs_c1
    ; Advance 1px forward!
    LD A, (IX+3)
    OR A
    JR NZ, .bs_ml
    INC (IX+1)
    JR .bs_sf
.bs_ml:
    DEC (IX+1)
.bs_sf:
    LD A, 2
    CALL PLAY_SFX
    RET
.bs_stl:
    LD A, (IX+3)
    XOR 1
    LD (IX+3), A
    LD (IX+0), ST_WALK
    LD A, 7
    CALL PLAY_SFX
    RET

; --- STATE 5: BLOCKER (Stands guard; falls if ground dug out beneath!) ---
LEM_BLOCK:
    CALL CHECK_FEET_IX
    RET NZ
    LD (IX+0), ST_FALL
    LD (IX+6), 0
    RET

; --- STATE 6: BUILDER (Lays 10 diagonal Golden Amber $B1 staircase steps!) ---
LEM_BUILD:
    LD A, (IX+4)
    OR A
    RET Z                   ; Lay 1 golden plank every 2 ticks!
    LD A, (IX+5)
    OR A
    JR Z, .bd_dn
    DEC (IX+5)

    ; Lay 5px-wide Golden Plank forward at y!
    LD A, (IX+3)
    OR A
    JR NZ, .bd_l
    LD B, (IX+1)
    INC B
    JR .bd_dr
.bd_l:
    LD A, (IX+1)
    SUB 2
    LD B, A
.bd_dr:
    LD C, (IX+2)
    LD D, 5
.bd_lp:
    PUSH DE
    CALL BUILD_PX_BC
    POP DE
    INC B
    DEC D
    JR NZ, .bd_lp

    ; Step diagonally up-forward (+2/-2 X, -1 Y) if head won't hit ceiling!
    LD A, (IX+2)
    CP 14
    JR C, .bd_dn
    LD A, (IX+3)
    OR A
    JR NZ, .bd_ml
    LD A, (IX+1)
    CP 244
    JR NC, .bd_dn
    ADD A, 2
    LD (IX+1), A
    JR .bd_up
.bd_ml:
    LD A, (IX+1)
    CP 10
    JR C, .bd_dn
    SUB 2
    LD (IX+1), A
.bd_up:
    DEC (IX+2)
    LD A, 3                 ; crisp plank-tap SFX!
    CALL PLAY_SFX
    RET
.bd_dn:
    LD (IX+0), ST_WALK
    RET

; --- STATE 7: BOMBER (Short countdown -> 9x9px crater carving!) ---
LEM_BOMB:
    DEC (IX+5)
    RET NZ
    ; Detonate 9x9px blast crater centered on (x+1, y-2)!
    LD A, (IX+2)
    SUB 6
    LD C, A
    LD E, 9
.bm_y:
    PUSH DE
    LD A, (IX+1)
    SUB 3
    LD B, A
    LD D, 9
.bm_x:
    PUSH DE
    CALL CARVE_PX_BC
    POP DE
    INC B
    DEC D
    JR NZ, .bm_x
    POP DE
    INC C
    DEC E
    JR NZ, .bm_y

    LD (IX+0), ST_OFF
    LD HL, LEM_OUT
    DEC (HL)
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; 60FPS PRECISION CURSOR, LEMMING HOVER INSPECTOR & JOB ASSIGNMENT
; ============================================================================
HANDLE_INPUTS:
    ; Restart Stage [R]
    LD A, (K_RKEY)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .hi_m
    CALL LOAD_STAGE
    RET
.hi_m:
    LD A, (G_MODE)
    OR A
    JR Z, .hi_pl
    ; Stage Clear or Failed: press [Z] / SPACE to advance or retry!
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (G_MODE)
    CP 1
    JR NZ, .hi_rt
    ; Advance to next stage (0 -> 1 -> 2 -> 0)
    LD A, (G_STAGE)
    INC A
    CP 3
    JR C, .st_s
    XOR A
.st_s:
    LD (G_STAGE), A
.hi_rt:
    CALL LOAD_STAGE
    RET

.hi_pl:
    ; Smooth 2px/frame Cursor movement across full 256x128 playfield!
    LD A, (K_L)
    OR A
    JR Z, .cr_r
    LD A, (CUR_X)
    CP 8
    JR C, .cr_r
    SUB 2
    LD (CUR_X), A
.cr_r:
    LD A, (K_R)
    OR A
    JR Z, .cr_u
    LD A, (CUR_X)
    CP 246
    JR NC, .cr_u
    ADD A, 2
    LD (CUR_X), A
.cr_u:
    LD A, (K_U)
    OR A
    JR Z, .cr_d
    LD A, (CUR_Y)
    CP 8
    JR C, .cr_d
    SUB 2
    LD (CUR_Y), A
.cr_d:
    LD A, (K_D)
    OR A
    JR Z, .hi_jb
    LD A, (CUR_Y)
    CP 120
    JR NC, .hi_jb
    ADD A, 2
    LD (CUR_Y), A

.hi_jb:
    ; Direct job select keys [1]..[5] or cycle with [X]!
    LD A, (K_1)
    OR A
    JR Z, .j2
    XOR A
    JR .jset
.j2:
    LD A, (K_2)
    OR A
    JR Z, .j3
    LD A, 1
    JR .jset
.j3:
    LD A, (K_3)
    OR A
    JR Z, .j4
    LD A, 2
    JR .jset
.j4:
    LD A, (K_4)
    OR A
    JR Z, .j5
    LD A, 3
    JR .jset
.j5:
    LD A, (K_5)
    OR A
    JR Z, .jcx
    LD A, 4
.jset:
    LD HL, SEL_JOB
    CP (HL)
    JR Z, .jcx
    LD (HL), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 1
    CALL PLAY_SFX
.jcx:
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .hi_fs
    LD A, (SEL_JOB)
    INC A
    CP 5
    JR C, .js2
    XOR A
.js2:
    LD (SEL_JOB), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 1
    CALL PLAY_SFX

.hi_fs:
    ; Toggle 1X / 2X Fast-Forward [S]
    LD A, (K_S)
    LD HL, OLD_S
    CALL EDGE_KEY
    OR A
    JR Z, .hi_hv
    LD A, (G_FAST)
    XOR 1
    LD (G_FAST), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 1
    CALL PLAY_SFX

.hi_hv:
    ; Find closest active Lemming under cursor (within +-8px X, +-8px Y)!
    CALL FIND_HOVER_LEM

    ; Assign Selected Job on [Z] / SPACE!
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (HOVER_IDX)
    CP $FF
    RET Z
    CALL ASSIGN_JOB_TO_HOVER
    RET

FIND_HOVER_LEM:
    LD A, $FF
    LD (TMP_0), A           ; best idx
    XOR A
    LD (TMP_1), A           ; best state
    LD IX, LEM_TBL
    LD B, 0                 ; idx 0..19
.fh_lp:
    LD A, (IX+0)
    OR A
    JR Z, .fh_nx
    ; Compare cursor (CUR_X, CUR_Y) vs lemming center (x+2, y-3)
    LD A, (IX+1)
    ADD A, 2
    LD HL, CUR_X
    SUB (HL)
    JR NC, .fhx
    NEG
.fhx:
    CP 9
    JR NC, .fh_nx
    LD A, (IX+2)
    SUB 3
    LD HL, CUR_Y
    SUB (HL)
    JR NC, .fhy
    NEG
.fhy:
    CP 9
    JR NC, .fh_nx
    ; Matched lemming B!
    LD A, B
    LD (TMP_0), A
    LD A, (IX+0)
    LD (TMP_1), A
    JR .fh_dn
.fh_nx:
    LD DE, 16
    ADD IX, DE
    INC B
    LD A, B
    CP MAX_LEMS
    JR C, .fh_lp
.fh_dn:
    LD A, (TMP_0)
    LD (HOVER_IDX), A
    LD A, (TMP_1)
    LD HL, HOVER_ST
    CP (HL)
    RET Z
    LD (HL), A
    LD A, 1
    LD (G_DIRTY), A
    RET

ASSIGN_JOB_TO_HOVER:
    ; Check skill stock JOB_CNT[SEL_JOB] > 0!
    LD A, (SEL_JOB)
    LD E, A
    LD D, 0
    LD HL, JOB_CNT
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z                   ; Out of skill uses!

    ; Locate target Lemming IX = LEM_TBL + HOVER_IDX * 16
    LD A, (HOVER_IDX)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, LEM_TBL
    ADD HL, DE
    PUSH HL
    POP IX

    ; Map SEL_JOB (0..4) -> State (3=DIG, 4=BASH, 5=BLOCK, 6=BUILD, 7=BOMB)
    LD A, (SEL_JOB)
    ADD A, 3
    ; Don't re-assign identical job (except Bomb can override Blocker!)
    CP (IX+0)
    RET Z
    ; Must be grounded for DIG/BASH/BLOCK/BUILD (BOMB works anywhere!)
    CP ST_BOMB
    JR Z, .as_ok
    LD B, A
    LD A, (IX+0)
    CP ST_FALL
    RET Z
    LD A, B
.as_ok:
    LD (IX+0), A
    ; Set job counter (BUILD=10 steps, BOMB=6 ticks)
    CP ST_BUILD
    JR NZ, .as_bm
    LD (IX+5), 10
    JR .as_dc
.as_bm:
    CP ST_BOMB
    JR NZ, .as_dc
    LD (IX+5), 6
.as_dc:
    ; Decrement JOB_CNT[SEL_JOB]
    LD A, (SEL_JOB)
    LD E, A
    LD D, 0
    LD HL, JOB_CNT
    ADD HL, DE
    DEC (HL)
    LD A, 3                 ; Crisp assignment confirmation beep!
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; HARDWARE SPRITES (ONLY 2 ACTIVE: CROSSHAIR CURSOR + EXIT PORTAL BEACON -> <=2/LINE!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; Sprite 0: Precision Crosshair Cursor (Cyan $07 normal, White Lock-Box $0F over Lemming!)
    LD A, (CUR_Y)
    SUB 6
    DEC A
    OUT (VDP_DATA), A
    LD A, (CUR_X)
    SUB 6
    OUT (VDP_DATA), A
    LD A, (HOVER_IDX)
    CP $FF
    LD A, 0                 ; Crosshair pat 0
    LD E, 7                 ; Electric Cyan
    JR Z, .sc_w
    LD A, 4                 ; Target Lock Box pat 1 (*4)
    LD E, 15                ; Bright White!
.sc_w:
    OUT (VDP_DATA), A
    LD A, E
    OUT (VDP_DATA), A

    ; Sprite 1: Animated Glowing Exit Portal Gate at (EXIT_X-8, EXIT_Y-14)!
    LD A, (EXIT_Y)
    SUB 14
    DEC A
    OUT (VDP_DATA), A
    LD A, (EXIT_X)
    SUB 8
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 8
    LD A, 8                 ; pat 2 (*4)
    JR Z, .se_p
    LD A, 12                ; pat 3 (*4)
.se_p:
    OUT (VDP_DATA), A
    LD A, 11                ; Warm Glowing Amber Portal!
    OUT (VDP_DATA), A

    LD A, $D0
    OUT (VDP_DATA), A
    RET

; ============================================================================
; BANK 2 COMMAND DASHBOARD PNT RENDERER (ROWS 16..23)
; ============================================================================
RENDER_DASH_PNT:
    ; 1) Bank 0 & Bank 1 identity 1-to-1 pixel framebuffer indices (0..255 x 2)
    LD HL, RAM_PNT
    XOR A
    LD B, 0
.id0:
    LD (HL), A
    INC A
    INC HL
    DJNZ .id0
    XOR A
    LD B, 0
.id1:
    LD (HL), A
    INC A
    INC HL
    DJNZ .id1

    ; 2) Clear Bank 2 Command Dashboard (rows 16..23)
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    ; Row 16: Metallic Separator Bar
    LD HL, RAM_PNT + 16*32
    LD B, 32
.mb_lp:
    LD (HL), 1
    INC HL
    DJNZ .mb_lp

    ; --- ROW 17: STATUS BAR (STG:1  OUT:16  IN:04/10  WALKER/2X) ---
    LD HL, STR_STG
    LD B, 1
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD A, (G_STAGE)
    ADD A, '1'
    LD (RAM_PNT + 17*32 + 5), A

    LD A, 15                ; Tiny Lemming icon!
    LD (RAM_PNT + 17*32 + 7), A
    LD A, (LEM_OUT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 9
    LD C, 17
    LD D, 0
    CALL PNT_STR

    LD HL, STR_IN
    LD B, 12
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD A, (LEM_IN)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 15
    LD C, 17
    LD D, 0
    CALL PNT_STR
    LD A, '/' + 96
    LD (RAM_PNT + 17*32 + 17), A
    LD A, (STG_GOAL)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 18
    LD C, 17
    LD D, 96
    CALL PNT_STR

    ; Right status: Hovered Lemming State OR Stage Clear/Failed Banner OR 2X badge!
    LD A, (G_MODE)
    CP 1
    JR Z, .st_cl
    CP 2
    JR Z, .st_fl
    LD A, (HOVER_ST)
    OR A
    JR Z, .st_sp
    ; Look up 6-char job name in STATE_NAMES[HOVER_ST - 1]
    DEC A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    ADD A, E
    ADD A, E                ; *7 (6 chars + null)
    LD E, A
    LD D, 0
    LD HL, STATE_NAMES
    ADD HL, DE
    LD B, 21
    LD C, 17
    LD D, 0
    CALL PNT_STR
    JR .st_sp
.st_cl:
    LD HL, STR_CLR
    LD B, 21
    LD C, 17
    LD D, 0
    CALL PNT_STR
    JR .dr_jobs
.st_fl:
    LD HL, STR_FAIL
    LD B, 21
    LD C, 17
    LD D, 0
    CALL PNT_STR
    JR .dr_jobs
.st_sp:
    LD A, (G_FAST)
    OR A
    LD HL, STR_1X
    JR Z, .sp_w
    LD HL, STR_2X
.sp_w:
    LD B, 29
    LD C, 17
    LD D, 0
    CALL PNT_STR

.dr_jobs:
    ; --- ROWS 19..21: 5 ICONIC JOB CARDS (6 cols each: start cols 1, 7, 13, 19, 25) ---
    LD B, 0                 ; job j = 0..4
.jb_lp:
    PUSH BC
    ; col0 = 1 + j*6
    LD A, B
    ADD A, A
    ADD A, B
    ADD A, A
    INC A
    LD (TMP_0), A           ; col0
    LD A, B
    LD (TMP_1), A           ; j

    ; Row 19: Top highlight bar (Cyan tile 6 if selected, Cobalt tile 2 if unselected!)
    LD A, (SEL_JOB)
    CP B
    LD E, 2
    JR NZ, .jt_u
    LD E, 6
.jt_u:
    LD A, (TMP_0)
    LD C, A
    LD B, 0
    LD HL, RAM_PNT + 19*32
    ADD HL, BC
    LD B, 5
.jt_l:
    LD (HL), E
    INC HL
    DJNZ .jt_l

    ; Row 20: [Icon] [3-char Label] (e.g. [ICO] DIG)
    LD A, (TMP_0)
    LD C, A
    LD B, 0
    LD HL, RAM_PNT + 20*32
    ADD HL, BC
    LD A, (TMP_1)
    ADD A, 10               ; Icons 10..14!
    LD (HL), A

    LD A, (TMP_1)
    ADD A, A
    ADD A, A                ; *4 (3 chars + null)
    LD E, A
    LD D, 0
    LD HL, JOB_LABELS
    ADD HL, DE
    LD A, (TMP_0)
    INC A
    INC A                   ; col0 + 2
    LD B, A
    LD C, 20
    LD A, (SEL_JOB)
    LD E, A
    LD A, (TMP_1)
    CP E
    LD D, 96                ; Soft Gray if unselected
    JR NZ, .jl_w
    LD D, 0                 ; Bright White if SELECTED!
.jl_w:
    CALL PNT_STR

    ; Row 21: [Remaining Count] + Bottom Cyan Highlight Bar if selected!
    LD A, (TMP_1)
    LD E, A
    LD D, 0
    LD HL, JOB_CNT
    ADD HL, DE
    LD A, (HL)
    CALL FMT_DEC2
    LD A, (TMP_0)
    INC A
    INC A
    LD B, A
    LD C, 21
    LD D, 0
    LD HL, NUM_STR
    CALL PNT_STR

    LD A, (SEL_JOB)
    LD E, A
    LD A, (TMP_1)
    CP E
    JR NZ, .jb_nx
    ; Put crisp Cyan selector arrows flanking count on row 21!
    LD A, (TMP_0)
    LD C, A
    LD B, 0
    LD HL, RAM_PNT + 21*32
    ADD HL, BC
    LD (HL), 8              ; '>' Cyan arrow
    INC HL
    INC HL
    INC HL
    INC HL
    LD (HL), 9              ; '<' Cyan arrow

.jb_nx:
    POP BC
    INC B
    LD A, B
    CP 5
    JP C, .jb_lp

    ; --- ROW 23: CONTROLS BAR ---
    LD A, (G_MODE)
    OR A
    JR NZ, .ct_nx
    LD HL, STR_CTRL
    LD B, 1
    LD C, 23
    LD D, 96
    CALL PNT_STR
    RET
.ct_nx:
    LD HL, STR_NEXT
    LD B, 4
    LD C, 23
    LD D, 0
    CALL PNT_STR
    RET

; Format 2-digit decimal A (0..99) -> NUM_STR ("00", 0)
FMT_DEC2:
    LD B, '0'
.f2_l:
    CP 10
    JR C, .f2_o
    SUB 10
    INC B
    JR .f2_l
.f2_o:
    ADD A, '0'
    LD (NUM_STR + 1), A
    LD A, B
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 2), A
    RET

; ============================================================================
; KEYBOARD & JOYSTICK INPUTS (ARROWS + SPACE/Z + X + S + R + 1..5)
; ============================================================================
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 12
    LD (HL), 0
    LDIR
    ; Row 8: b0=SPACE, b4=L, b5=U, b6=D, b7=R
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
    ; Row 5: b0=S, b5=X, b7=Z
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r5x
    LD A, 1
    LD (K_S), A
.r5x:
    BIT 5, B
    JR NZ, .r5z
    LD A, 1
    LD (K_B), A
.r5z:
    BIT 7, B
    JR NZ, .r4r
    LD A, 1
    LD (K_A), A
.r4r:
    ; Row 4: b7=R
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r0n
    LD A, 1
    LD (K_RKEY), A
.r0n:
    ; Row 0: b1='1', b2='2', b3='3', b4='4', b5='5'
    XOR A
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (K_1), A
.n2:
    BIT 2, B
    JR NZ, .n3
    LD A, 1
    LD (K_2), A
.n3:
    BIT 3, B
    JR NZ, .n4
    LD A, 1
    LD (K_3), A
.n4:
    BIT 4, B
    JR NZ, .n5
    LD A, 1
    LD (K_4), A
.n5:
    BIT 5, B
    JR NZ, .joy
    LD A, 1
    LD (K_5), A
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

; ============================================================================
; PSG SOUND EFFECTS (1=CLICK, 2=DIG/BASH, 3=ASSIGN/BUILD, 4=RESCUE, 5=CLEAR, 6=BOMB/SPLAT, 7=STEEL)
; ============================================================================
PLAY_SFX:
    LD (SFX_TYPE), A
    CP 5
    LD A, 20
    JR Z, .st
    CP 6
    LD A, 14
    JR Z, .st
    CP 4
    LD A, 12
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
    JR Z, .s_dig
    CP 3
    JR Z, .s_asg
    CP 4
    JR Z, .s_res
    CP 5
    JR Z, .s_clr
    CP 6
    JP Z, .s_bom
    CP 7
    JP Z, .s_stl
    ; 1 = UI Click
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $48
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_dig:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 12
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_asg:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $2C
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_res:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, C
    ADD A, $1C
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
.s_clr:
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
.s_bom:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 26
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.s_stl:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $14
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

; ============================================================================
; 3 HAND-CRAFTED PUZZLE STAGE BLUEPRINTS (COMPACT VECTOR TERRAIN!)
; Rect: DB x0, y0, w, h, color ($A1=Sand, $31=Grass, $61=Brick, $E1=Steel), style (0..3)
; ============================================================================
STAGE_PTRS:
    DW STAGE_1_DATA, STAGE_2_DATA, STAGE_3_DATA

; STAGE 1: "DIG & BASH" — Enclosed Upper Mossy Plateau -> Dig Down -> Bash Thick Brick Pillar -> Exit!
STAGE_1_DATA:
    DB 18, 10               ; total=18 lemmings, goal=10 saved!
    DB 48, 16               ; Entry Hatch (48, 16)
    DB 212, 84              ; Exit Portal (212, 84) standing right on emerald grass!
    DB 8, 8, 6, 8, 4        ; Job counts: DIG, BSH, BLK, BLD, BOM
    ; Upper Mossy Chamber (walls drawn first so grass stays lush $31 across entire floor!)
    DB 24, 16, 8,   24, $61, 2   ; Left brick wall
    DB 120, 16, 8,  24, $61, 2   ; Right brick wall
    DB 24, 40, 104, 12, $A1, 0   ; Upper sandstone plateau (y=40..51)
    DB 24, 37, 104, 3,  $31, 1   ; Lush emerald grass crust (y=37..39)
    ; Mid Cavern Walls & Bashable Brick Pillar (drawn before grass floor!)
    DB 24, 56, 8,   32, $61, 2   ; Left lower retaining wall
    DB 224, 62, 8,  26, $61, 2   ; Right backstop wall behind Exit
    DB 144, 60, 16, 25, $61, 2   ; 16px thick terracotta brick pillar (y=60..84)
    ; Mid Cavern Floor spanning to Exit Portal
    DB 24, 88, 208, 14, $A1, 0   ; Lower sandstone floor (y=88..101)
    DB 24, 85, 208, 3,  $31, 1   ; Emerald grass crust (y=85..87)
    ; Decorative Indestructible Steel Foundation Bar underneath
    DB 64, 112, 128, 8, $E1, 3
    DB $FF

; STAGE 2: "STAIRWAY" — Twin Cliffs over Abyss -> Block Swarm + Build Golden Staircase to Exit!
STAGE_2_DATA:
    DB 16, 10               ; total=16, goal=10
    DB 44, 16               ; Entry Hatch
    DB 208, 60              ; Exit Portal on Right Cliff!
    DB 4, 4, 6, 12, 4       ; Lots of Builders + Blockers!
    ; Left Mossy Cliff (wall first, grass top last!)
    DB 16, 36, 8,  36, $61, 2
    DB 16, 72, 92, 16, $A1, 0
    DB 16, 69, 92, 3,  $31, 1
    ; Right High Cliff (34px chasm x=108..141, 8px higher -> 2 Golden Staircases span it!)
    DB 228, 36, 8,  28, $61, 2
    DB 140, 64, 96, 16, $A1, 0
    DB 140, 61, 96, 3,  $31, 1
    ; Small decorative floating rock pillar below chasm
    DB 118, 102, 16, 12, $61, 2
    DB $FF

; STAGE 3: "STEEL VAULT" — Indestructible Steel Left Floor -> Dig Right Sandstone -> Bash Lower Gate!
STAGE_3_DATA:
    DB 20, 12               ; FULL 20 LEMMINGS SIMULTANEOUSLY! Goal=12!
    DB 44, 16               ; Entry Hatch
    DB 212, 92              ; Exit Portal in Lower Vault
    DB 8, 8, 6, 8, 4
    ; Upper Floor: Left half INDESTRUCTIBLE STEEL ($E1), Right half soft Sandstone ($A1)!
    DB 16, 44, 88, 10, $E1, 3    ; Steel floor (clangs if you try to dig here!)
    DB 104, 44, 72, 10, $A1, 0   ; Diggable Sandstone section!
    DB 104, 41, 72, 3,  $31, 1   ; Grass top
    DB 16, 18, 8,   28, $E1, 3   ; Left steel wall
    DB 168, 18, 8,  28, $E1, 3   ; Right steel wall
    ; Lower Crystal Vault Floor
    DB 24, 96, 208, 14, $A1, 0
    DB 24, 94, 208, 3,  $31, 1
    DB 24, 62, 8,   34, $E1, 3   ; Left steel wall
    DB 224, 66, 8,  30, $E1, 3   ; Right steel wall
    ; Steel-Capped Brick Gate (top=Steel $E1, bottom=Bashable Brick $61!)
    DB 152, 62, 16, 14, $E1, 3   ; Upper steel cap
    DB 152, 76, 16, 20, $61, 2   ; Lower bashable brick gate!
    DB $FF

BIT_MASK:       DB $80, $40, $20, $10, $08, $04, $02, $01

STR_STG:        DB "STG:", 0
STR_IN:         DB "IN:", 0
STR_1X:         DB "1X", 0
STR_2X:         DB "2X", 0
STR_CLR:        DB "CLEAR!  ", 0
STR_FAIL:       DB "RETRY!  ", 0
STR_CTRL:       DB "Z:USE X:JOB S:2X R:RST", 0
STR_NEXT:       DB "PRESS [Z] NEXT / RETRY", 0

JOB_LABELS:
    DB "DIG", 0
    DB "BSH", 0
    DB "BLK", 0
    DB "BLD", 0
    DB "BOM", 0

STATE_NAMES:
    DB "WALKER", 0
    DB "FALLER", 0
    DB "DIGGER", 0
    DB "BASHER", 0
    DB "BLOCKR", 0
    DB "BUILDR", 0
    DB "BOMBER", 0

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
    INCBIN "build/wave3_assets/lm_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave3_assets/lm_pct2.bin"
DATA_SGT:
    INCBIN "build/wave3_assets/lm_sgt.bin"
DATA_LEM4X6:
    INCBIN "build/wave3_assets/lm_spr4x6.bin"
