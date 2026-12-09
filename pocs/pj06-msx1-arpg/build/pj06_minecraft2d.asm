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
RAM_PNT     EQU $C000       ; 768B
RAM_SAT     EQU $C300       ; 32B
WORLD_MAP   EQU $C400       ; 1024B (64 cols x 16 rows live destructible/buildable terrain!)

; 2 Night Zombies (6B each at $C800): +0: active, +1: wx(tile 0..63), +2: wy(px), +3: hp, +4: cd, +5: fl
ZOMB_TBL    EQU $C800

V_FRAME     EQU $C840
M2_MODE     EQU $C842       ; 0=PLAY, 1=DEAD
CAM_COL     EQU $C843       ; Viewport left tile col (0..32)
PL_WX       EQU $C844       ; 2B World pixel X (8..500)
PL_WY       EQU $C846       ; 1B World pixel Y (0..112)
PL_VY       EQU $C847       ; signed vertical velocity
PL_FACE     EQU $C848       ; 0=Right, 1=Left
PL_AIM_D    EQU $C849       ; 0=Forward, 1=Down (dig under feet!), 2=Up!
PL_HP       EQU $C84A       ; 0..100
PL_SWORD    EQU $C84B       ; 0=PICKAXE, 1=IRON SWORD!
PL_HURT     EQU $C84C

; Inventory Resources (0..99 each!)
INV_WOOD    EQU $C850
INV_STONE   EQU $C851
INV_ORE     EQU $C852
INV_DIAM    EQU $C853
INV_TORCH   EQU $C854
INV_BRICK   EQU $C855
SEL_ITEM    EQU $C856       ; 0=WOOD(7), 1=STONE(4), 2=TORCH(9), 3=BRICK(10)

; Cursor World Tile coords (0..63, 0..15)
CUR_TC      EQU $C858
CUR_TR      EQU $C859
SPARK_TMR   EQU $C85A
SPARK_SX    EQU $C85B
SPARK_SY    EQU $C85C

; Day / Sunset / Night Cycle
DAY_PHASE   EQU $C85E       ; 0=DAY (sky 0), 1=SUNSET (sky 13), 2=NIGHT (sky 12)
DAY_TMR     EQU $C85F       ; countdown ticks (0..255 -> advances phase!)
DAY_SUB     EQU $C860

MSG_ID      EQU $C862
BG_DIRTY    EQU $C863
HUD_DIRTY   EQU $C864       ; b0=R17, b1=R18, b2=R20

SFX_TMR     EQU $C868
SFX_TYPE    EQU $C869

K_L         EQU $C870
K_R         EQU $C871
K_U         EQU $C872
K_D         EQU $C873
K_MINE      EQU $C874       ; Z / SPACE
K_BUILD     EQU $C875       ; X
K_CRAFT     EQU $C876       ; C
K_RST       EQU $C877       ; R
OLD_U       EQU $C878
OLD_MINE    EQU $C879
OLD_BUILD   EQU $C87A
OLD_CRAFT   EQU $C87B
OLD_RST     EQU $C87C

TMP_0       EQU $C880
TMP_1       EQU $C881
LINE_STR    EQU $C8A0       ; 64B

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
    LD B, $E2               ; SCREEN 2 + 16x16 HW Sprites!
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

    ; Upload Sandbox Terrain Tileset into Banks 0 & 1 ONCE!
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
    LD BC, 128
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_WORLD

; ============================================================================
; LOCKED 60.0 FPS MAIN LOOP
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    CALL BLIT_SAT
    LD A, (BG_DIRTY)
    OR A
    JR Z, .chk_hud
    XOR A
    LD (BG_DIRTY), A
    CALL RENDER_VIEWPORT_PNT
    CALL BLIT_PNT_TOP
.chk_hud:
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .vdp_ok
    CALL RENDER_HUD_DIRTY
.vdp_ok:
    EI

    CALL READ_INPUTS
    CALL SANDBOX_UPDATE
    CALL SFX_UPDATE
    JP MAIN_LOOP

BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; ============================================================================
; ONE-TIME BANK 2 CONSOLE SETUP
; ============================================================================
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
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 29
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 29
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 29
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 29
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 29
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_PGT2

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

; ============================================================================
; PROCEDURAL 64x16 OVERWORLD + UNDERGROUND ORE & DIAMOND CAVERN GENERATOR!
; ============================================================================
INIT_WORLD:
    XOR A
    LD (M2_MODE), A
    LD (CAM_COL), A
    LD (PL_VY), A
    LD (PL_FACE), A
    LD (PL_AIM_D), A
    LD (PL_SWORD), A
    LD (PL_HURT), A
    LD (SEL_ITEM), A
    LD (SPARK_TMR), A
    LD (DAY_PHASE), A
    LD (DAY_SUB), A
    LD (MSG_ID), A
    LD (ZOMB_TBL + 0), A
    LD (ZOMB_TBL + 6), A

    LD A, 100
    LD (PL_HP), A
    LD A, 180
    LD (DAY_TMR), A
    ; Starting pack: 4 Wood, 4 Stone, 1 Ore, 0 Diamond, 2 Torches, 2 Bricks
    LD A, 4
    LD (INV_WOOD), A
    LD (INV_STONE), A
    LD A, 1
    LD (INV_ORE), A
    XOR A
    LD (INV_DIAM), A
    LD A, 2
    LD (INV_TORCH), A
    LD (INV_BRICK), A

    ; Spawn Crafter on surface meadow at world pixel X=96 (col 12), Y=48 (standing on row 8 grass!)
    LD HL, 96
    LD (PL_WX), HL
    LD A, 48
    LD (PL_WY), A

    ; Generate 64x16 Terrain into WORLD_MAP:
    ;   Rows 0..7:  Sky (0)
    ;   Row  8:     Grass Surface (2)
    ;   Rows 9..10: Dirt (3)
    ;   Rows 11..14: Stone (4) w/ Gold Ore (5), Cyan Diamonds (6) & Underground Cavern (1)!
    ;   Row  15:    Indestructible Bedrock (11)
    LD HL, WORLD_MAP
    LD BC, 512              ; Rows 0..7 Sky (0)
    LD A, 0
    CALL FILL_HL_BC_A
    LD BC, 64               ; Row 8 Grass (2)
    LD A, 2
    CALL FILL_HL_BC_A
    LD BC, 128              ; Rows 9..10 Dirt (3)
    LD A, 3
    CALL FILL_HL_BC_A
    LD BC, 256              ; Rows 11..14 Stone (4)
    LD A, 4
    CALL FILL_HL_BC_A
    LD BC, 64               ; Row 15 Bedrock (11)
    LD A, 11
    CALL FILL_HL_BC_A

    ; Stamp 6 Chop-able Surface Trees (Trunk 7 rows 5..7 + Leaves 8 canopy rows 3..4)!
    LD HL, TREE_COLS
    LD B, 6
.tr_l:
    PUSH BC
    PUSH HL
    LD A, (HL)              ; col
    CALL STAMP_TREE_COL
    POP HL
    INC HL
    POP BC
    DJNZ .tr_l

    ; Scatter Rich Gold Ore Veins (tile 5) on rows 10..12 & Glowing Cyan Diamonds (tile 6) on rows 13..14!
    LD HL, ORE_POS
    LD B, 10
.or_l:
    PUSH BC
    LD C, (HL)              ; col
    INC HL
    LD B, (HL)              ; row
    INC HL
    LD A, (HL)              ; tile (5=Ore, 6=Diamond, 1=Cave air!)
    INC HL
    PUSH HL
    CALL SET_WORLD_CBA
    POP HL
    POP BC
    DJNZ .or_l

    ; Carve a Natural Underground Cavern Pocket (rows 12..13, cols 18..25 = tile 1 Cave Air) w/ Torch!
    LD HL, WORLD_MAP + 12*64 + 18
    LD B, 8
.cv1: LD (HL), 1
      INC HL
      DJNZ .cv1
    LD HL, WORLD_MAP + 13*64 + 18
    LD B, 8
.cv2: LD (HL), 1
      INC HL
      DJNZ .cv2
    LD A, 9                 ; Torch illuminating the underground cavern!
    LD (WORLD_MAP + 12*64 + 21), A
    LD A, 6                 ; Exposed Cyan Diamond right inside the cavern!
    LD (WORLD_MAP + 14*64 + 22), A

    ; Starter Wooden Workbench Pillar & Torch near spawn!
    LD A, 7
    LD (WORLD_MAP + 7*64 + 15), A
    LD A, 9
    LD (WORLD_MAP + 7*64 + 10), A

    LD A, 1
    LD (BG_DIRTY), A
    LD A, $07
    LD (HUD_DIRTY), A
    RET

FILL_HL_BC_A:
.fl: LD (HL), A
     INC HL
     DEC BC
     LD A, B
     OR C
     RET Z
     DEC HL
     LD A, (HL)
     INC HL
     JR .fl

STAMP_TREE_COL:
    ; Trunk at rows 5, 6, 7
    LD C, A
    LD B, 7
    LD A, 7
    CALL SET_WORLD_CBA
    LD B, 6
    LD A, 7
    CALL SET_WORLD_CBA
    LD B, 5
    LD A, 7
    CALL SET_WORLD_CBA
    ; Canopy leaves (rows 3..4, cols C-1..C+1)
    LD B, 4
    DEC C
    LD A, 8
    CALL SET_WORLD_CBA
    INC C
    LD A, 8
    CALL SET_WORLD_CBA
    INC C
    LD A, 8
    CALL SET_WORLD_CBA
    LD B, 3
    DEC C
    LD A, 8
    CALL SET_WORLD_CBA
    RET

; Set WORLD_MAP[row=B, col=C] = A (preserves B, C)
SET_WORLD_CBA:
    PUSH BC
    PUSH AF
    CALL GET_WORLD_PTR_BC
    POP AF
    LD (HL), A
    POP BC
    RET

; Get WORLD_MAP ptr for (row=B 0..15, col=C 0..63) -> HL!
GET_WORLD_PTR_BC:
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; row * 64!
    LD E, C
    LD D, 0
    ADD HL, DE
    LD DE, WORLD_MAP
    ADD HL, DE
    RET

; Copy 32x16 visible window starting at CAM_COL into RAM_PNT (converting Sky 0 -> Day/Sunset/Night!)
RENDER_VIEWPORT_PNT:
    LD A, (DAY_PHASE)
    OR A
    LD D, 0                 ; Day Sky (Blue)
    JR Z, .sk_ok
    CP 1
    LD D, 13                ; Sunset Sky (Crimson)
    JR Z, .sk_ok
    LD D, 12                ; Night Sky (Starry Black)
.sk_ok:
    ; D = sky tile! Copy 16 rows x 32 cols from WORLD_MAP + r*64 + CAM_COL -> RAM_PNT + r*32!
    LD HL, WORLD_MAP
    LD A, (CAM_COL)
    LD E, A
    LD B, 0
    LD C, E
    ADD HL, BC              ; src = WORLD_MAP + CAM_COL
    LD IY, RAM_PNT          ; dst = RAM_PNT
    LD C, 16                ; 16 rows
.rv_r:
    PUSH HL
    LD B, 32
.rv_c:
    LD A, (HL)
    OR A
    JR NZ, .rv_w
    LD A, D                 ; Apply live Day/Sunset/Night sky color!
.rv_w:
    LD (IY+0), A
    INC HL
    INC IY
    DJNZ .rv_c
    POP HL
    LD A, L
    ADD A, 64
    LD L, A
    JR NC, .rv_nr
    INC H
.rv_nr:
    DEC C
    JR NZ, .rv_r
    RET

; ============================================================================
; SANDBOX ENGINE: MOVEMENT, GRAVITY, MINING, BUILDING, CRAFTING & NIGHT ZOMBIES!
; ============================================================================
SANDBOX_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .md_c
    CALL INIT_WORLD
    LD A, 1
    CALL PLAY_SFX
    RET
.md_c:
    LD A, (M2_MODE)
    OR A
    RET NZ

    LD A, (SPARK_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (SPARK_TMR), A
.t1:
    LD A, (PL_HURT)
    OR A
    JR Z, .day_c
    DEC A
    LD (PL_HURT), A

.day_c:
    ; 1) Day -> Sunset -> Starry Night Cycle (advances every ~18 seconds!)
    LD HL, DAY_SUB
    INC (HL)
    LD A, (HL)
    AND 3
    JR NZ, .mv_c
    LD HL, DAY_TMR
    DEC (HL)
    JR NZ, .mv_c
    LD (HL), 220
    LD A, (DAY_PHASE)
    INC A
    CP 3
    JR C, .dp_s
    XOR A
.dp_s:
    LD (DAY_PHASE), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, (DAY_PHASE)
    CP 2
    JR NZ, .mv_c
    ; NIGHT FALLS!! Spawn 2 Surface Night Zombies!
    CALL SPAWN_ZOMBIES
    LD A, 5                 ; "NIGHT FALLS!! ZOMBIES EMERGE - FIGHT OR BUILD SHELTER!"
    CALL SET_MSG_A

.mv_c:
    ; 2) Horizontal Movement (2px/frame) w/ Solid Block Collision & Smooth Camera Follow!
    XOR A
    LD (PL_AIM_D), A
    LD A, (K_D)
    OR A
    JR Z, .ml_c
    LD A, 1                 ; Holding DOWN aims cursor directly below feet for shaft mining!
    LD (PL_AIM_D), A
.ml_c:
    LD A, (K_L)
    OR A
    JR Z, .mr_c
    LD A, 1
    LD (PL_FACE), A
    LD HL, (PL_WX)
    DEC HL
    DEC HL
    LD A, H
    OR A
    JR NZ, .ml_ok
    LD A, L
    CP 8
    JR C, .jm_c
.ml_ok:
    PUSH HL
    CALL CHECK_BODY_SOLID_HL
    POP HL
    JR NZ, .jm_c
    LD (PL_WX), HL
    JR .jm_c

.mr_c:
    LD A, (K_R)
    OR A
    JR Z, .jm_c
    XOR A
    LD (PL_FACE), A
    LD HL, (PL_WX)
    INC HL
    INC HL
    ; Clamp right edge at 496px ($01F0)
    LD A, H
    CP 1
    JR C, .mr_ok
    LD A, L
    CP $F0
    JR NC, .jm_c
.mr_ok:
    PUSH HL
    CALL CHECK_BODY_SOLID_HL
    POP HL
    JR NZ, .jm_c
    LD (PL_WX), HL

.jm_c:
    ; 3) Jump [UP] & Gravity Physics!
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .grav
    ; Jump if feet resting on solid block!
    LD A, (PL_WY)
    ADD A, 16
    SRL A
    SRL A
    SRL A
    LD B, A                 ; row below feet
    CALL GET_PL_COL_C
    CALL IS_SOLID_BC
    JR Z, .grav
    LD A, -5 & $FF
    LD (PL_VY), A
    LD A, 1
    CALL PLAY_SFX

.grav:
    ; Apply PL_VY to PL_WY with ceiling/floor solid block snapping!
    LD A, (PL_VY)
    OR A
    JR Z, .gr_chk
    BIT 7, A
    JR NZ, .gr_up
    ; Falling down
    LD B, A
    LD A, (PL_WY)
    ADD A, B
    CP 112
    JR C, .gf_ok
    LD A, 112
.gf_ok:
    LD (TMP_0), A           ; candidate new Y
    ADD A, 15
    SRL A
    SRL A
    SRL A
    LD B, A                 ; feet row
    CALL GET_PL_COL_C
    CALL IS_SOLID_BC
    JR NZ, .gf_land
    LD A, (TMP_0)
    LD (PL_WY), A
    JR .gr_acc
.gf_land:
    ; Snap cleanly onto top of solid block!
    LD A, B
    DEC A
    DEC A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_WY), A
    XOR A
    LD (PL_VY), A
    JR .cam_upd
.gr_up:
    ; Rising up
    LD B, A
    LD A, (PL_WY)
    ADD A, B
    BIT 7, A
    JR Z, .gu_ok
    XOR A
.gu_ok:
    LD (TMP_0), A
    SRL A
    SRL A
    SRL A
    LD B, A
    CALL GET_PL_COL_C
    CALL IS_SOLID_BC
    JR NZ, .gu_bonk
    LD A, (TMP_0)
    LD (PL_WY), A
    JR .gr_acc
.gu_bonk:
    XOR A
    LD (PL_VY), A
    JR .gr_acc
.gr_chk:
    ; Check if ground beneath feet disappeared (e.g. dug straight down!)
    LD A, (PL_WY)
    ADD A, 16
    SRL A
    SRL A
    SRL A
    LD B, A
    CALL GET_PL_COL_C
    CALL IS_SOLID_BC
    JR NZ, .cam_upd
.gr_acc:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .cam_upd
    LD A, (PL_VY)
    INC A
    CP 5
    JR C, .gv_s
    LD A, 4
.gv_s:
    LD (PL_VY), A

.cam_upd:
    ; 4) Smooth Camera Panning (keep player centered within cols 12..20!)
    CALL GET_PL_COL_C       ; C = player world tile col (0..63)
    LD A, C
    SUB 15
    JR NC, .cm_1
    XOR A
.cm_1:
    CP 33
    JR C, .cm_2
    LD A, 32
.cm_2:
    LD HL, CAM_COL
    CP (HL)
    JR Z, .cur_upd
    LD (HL), A
    LD A, 1
    LD (BG_DIRTY), A

.cur_upd:
    ; 5) Update Target Block Cursor (CUR_TC, CUR_TR) around Crafter!
    CALL GET_PL_COL_C       ; C = player col
    LD A, (PL_WY)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD B, A                 ; B = player body row
    LD A, (PL_AIM_D)
    OR A
    JR Z, .cu_fwd
    ; Holding DOWN -> target block directly beneath feet (row + 1)!
    INC B
    LD A, B
    CP 15
    JR C, .cu_s
    LD B, 14
    JR .cu_s
.cu_fwd:
    LD A, (PL_FACE)
    OR A
    JR Z, .cu_r
    DEC C
    JR .cu_s
.cu_r:
    INC C
.cu_s:
    LD A, C
    AND 63
    LD (CUR_TC), A
    LD A, B
    AND 15
    LD (CUR_TR), A

    ; 6) [Z/SPACE]: MINE BLOCK OR SLASH NIGHT ZOMBIE!!
    LD A, (K_MINE)
    LD HL, OLD_MINE
    CALL EDGE_KEY
    OR A
    JR Z, .bld_c
    CALL DO_MINE_OR_ATTACK

.bld_c:
    ; 7) [X]: PLACE SELECTED BLOCK AT CURSOR!
    LD A, (K_BUILD)
    LD HL, OLD_BUILD
    CALL EDGE_KEY
    OR A
    JR Z, .crf_c
    CALL DO_PLACE_BLOCK

.crf_c:
    ; 8) [C]: CRAFT & CYCLE SELECTED BLOCK!
    LD A, (K_CRAFT)
    LD HL, OLD_CRAFT
    CALL EDGE_KEY
    OR A
    JR Z, .zmb_c
    CALL DO_CRAFT_CYCLE

.zmb_c:
    ; 9) Step Night Zombies
    CALL STEP_ZOMBIES
    RET

; Mine targeted block (CUR_TC, CUR_TR) OR slash nearby Night Zombie!
DO_MINE_OR_ATTACK:
    ; First check if a Night Zombie is right in front of Crafter!
    LD IX, ZOMB_TBL
    LD B, 2
.az_l:
    LD A, (IX+0)
    OR A
    JR Z, .az_n
    CALL GET_PL_COL_C
    LD A, (IX+1)
    SUB C
    CALL ABS_A
    CP 3
    JR NC, .az_n
    ; SLASH NIGHT ZOMBIE!!
    LD A, (PL_SWORD)
    INC A                   ; 1 dmg Pickaxe, 2 dmg Iron Sword!
    LD E, A
    LD A, (IX+3)
    SUB E
    JR Z, .zk_d
    JR C, .zk_d
    LD (IX+3), A
    LD (IX+5), 8
    LD A, 1
    CALL PLAY_SFX
    RET
.zk_d:
    LD (IX+0), 0
    LD HL, INV_ORE
    INC (HL)                ; Zombie drops +1 Iron Ore!
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 6                 ; "SLAIN NIGHT ZOMBIE!! LOOTED +1 IRON ORE!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET
.az_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .az_l

    ; Mine block at (CUR_TR, CUR_TC)!
    LD A, (CUR_TR)
    LD B, A
    LD A, (CUR_TC)
    LD C, A
    CALL GET_WORLD_PTR_BC
    LD A, (HL)
    OR A
    RET Z                   ; Sky air
    CP 1
    RET Z                   ; Cave air
    CP 11
    RET Z                   ; Indestructible Bedrock!
    ; Break block -> replace with Sky (0) if row <= 8 else Cave Air (1)!
    LD D, A                 ; save mined block type!
    LD A, B
    CP 9
    LD A, 0
    JR C, .mb_r
    LD A, 1
.mb_r:
    LD (HL), A
    LD A, 1
    LD (BG_DIRTY), A
    ; Trigger crisp Mining Spark at cursor!
    LD A, (CUR_TC)
    LD HL, CAM_COL
    SUB (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (SPARK_SX), A
    LD A, (CUR_TR)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (SPARK_SY), A
    LD A, 7
    LD (SPARK_TMR), A
    LD A, 4
    CALL PLAY_SFX

    ; Award Resource into Inventory!
    LD A, D
    CP 7                    ; Wood Trunk
    JR Z, .g_wd
    CP 8                    ; Leaves -> Wood
    JR Z, .g_wd
    CP 5                    ; Gold/Iron Ore!
    JR Z, .g_or
    CP 6                    ; Cyan Diamond!!
    JR Z, .g_dm
    CP 9                    ; Torch pickup
    JR Z, .g_tr
    CP 10                   ; Brick pickup
    JR Z, .g_br
    ; Dirt/Grass/Stone -> +1 STONE!
    LD HL, INV_STONE
    INC (HL)
    LD A, 1                 ; "MINED STONE/EARTH!! +1 STONE ADDED!"
    JR .g_dn
.g_wd:
    LD HL, INV_WOOD
    INC (HL)
    LD A, 1                 ; "CHOPPED TIMBER!! +1 WOOD ADDED!"
    JR .g_dn
.g_or:
    LD HL, INV_ORE
    INC (HL)
    LD A, 2                 ; "MINED GOLD/IRON ORE!! READY FOR CRAFTING!"
    JR .g_dn
.g_dm:
    LD HL, INV_DIAM
    INC (HL)
    LD A, 2                 ; "FOUND CYAN DIAMOND VEIN!! RARE TREASURE!"
    JR .g_dn
.g_tr:
    LD HL, INV_TORCH
    INC (HL)
    LD A, 1
    JR .g_dn
.g_br:
    LD HL, INV_BRICK
    INC (HL)
    LD A, 1
.g_dn:
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

; Place selected block (SEL_ITEM = 0:WOOD, 1:STONE, 2:TORCH, 3:BRICK) at (CUR_TR, CUR_TC)!
DO_PLACE_BLOCK:
    LD A, (CUR_TR)
    LD B, A
    LD A, (CUR_TC)
    LD C, A
    CALL GET_WORLD_PTR_BC
    LD A, (HL)
    CP 2
    RET NC                  ; Only place into Air (0) or Cave Air (1)!
    LD A, (SEL_ITEM)
    OR A
    JR Z, .pb_wd
    CP 1
    JR Z, .pb_st
    CP 2
    JR Z, .pb_tr
    ; Brick (10)
    LD A, (INV_BRICK)
    OR A
    RET Z
    DEC A
    LD (INV_BRICK), A
    LD (HL), 10
    JR .pb_ok
.pb_wd:
    LD A, (INV_WOOD)
    OR A
    RET Z
    DEC A
    LD (INV_WOOD), A
    LD (HL), 7
    JR .pb_ok
.pb_st:
    LD A, (INV_STONE)
    OR A
    RET Z
    DEC A
    LD (INV_STONE), A
    LD (HL), 4
    JR .pb_ok
.pb_tr:
    LD A, (INV_TORCH)
    OR A
    RET Z
    DEC A
    LD (INV_TORCH), A
    LD (HL), 9
.pb_ok:
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 3                 ; "PLACED BLOCK!! BUILD SHELTERS, BRIDGES & TORCHES!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

; [C]: Auto-Craft upgrade/materials if resources available + cycle selected block!
DO_CRAFT_CYCLE:
    ; Priority 1: Craft IRON SWORD (2 ORE + 1 WOOD) if not yet forged!
    LD A, (PL_SWORD)
    OR A
    JR NZ, .cr_br
    LD A, (INV_ORE)
    CP 2
    JR C, .cr_br
    LD A, (INV_WOOD)
    OR A
    JR Z, .cr_br
    DEC A
    LD (INV_WOOD), A
    LD A, (INV_ORE)
    SUB 2
    LD (INV_ORE), A
    LD A, 1
    LD (PL_SWORD), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4                 ; "CRAFTED IRON SWORD!! 2X DAMAGE VS NIGHT ZOMBIES!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET
.cr_br:
    ; Priority 2: Craft +2 BRICKS from 2 STONE (or +2 TORCHES from 1 WOOD + 1 ORE)!
    LD A, (INV_STONE)
    CP 2
    JR C, .cr_tr
    SUB 2
    LD (INV_STONE), A
    LD A, (INV_BRICK)
    ADD A, 2
    LD (INV_BRICK), A
    LD A, 3                 ; Select BRICK automatically!
    LD (SEL_ITEM), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 4
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET
.cr_tr:
    ; Cycle selected placement block (0..3)
    LD A, (SEL_ITEM)
    INC A
    AND 3
    LD (SEL_ITEM), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
    RET

SPAWN_ZOMBIES:
    CALL GET_PL_COL_C
    LD IX, ZOMB_TBL
    LD (IX+0), 1
    LD A, C
    ADD A, 10
    CP 60
    JR C, .sz1
    LD A, 60
.sz1:
    LD (IX+1), A
    LD (IX+2), 48
    LD (IX+3), 2
    LD (IX+4), 0
    LD (IX+5), 0
    RET

STEP_ZOMBIES:
    LD A, (V_FRAME)
    AND 7
    RET NZ
    LD IX, ZOMB_TBL
    LD A, (IX+0)
    OR A
    RET Z
    CALL GET_PL_COL_C
    LD A, C
    CP (IX+1)
    JR Z, .zm_h
    JR C, .zm_l
    INC (IX+1)
    JR .zm_h
.zm_l:
    DEC (IX+1)
.zm_h:
    LD A, (IX+1)
    SUB C
    CALL ABS_A
    CP 2
    RET NC
    LD A, (PL_HURT)
    OR A
    RET NZ
    LD A, 30
    LD (PL_HURT), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (PL_HP)
    SUB 12
    JR Z, .m2_d
    JR C, .m2_d
    LD (PL_HP), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET
.m2_d:
    XOR A
    LD (PL_HP), A
    LD A, 1
    LD (M2_MODE), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

; Check if Crafter body at world pixel X=HL (width 8px, height 16px at PL_WY) hits solid block!
CHECK_BODY_SOLID_HL:
    ; col = (HL + 4) >> 3
    LD DE, 4
    ADD HL, DE
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD C, L                 ; col 0..63
    LD A, (PL_WY)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD B, A                 ; head row
    PUSH BC
    CALL IS_SOLID_BC
    POP BC
    RET NZ
    INC B                   ; torso row
    JP IS_SOLID_BC

; Returns Z if passable (Sky 0, Cave 1, Leaves 8, Torch 9), NZ if solid!
IS_SOLID_BC:
    LD A, B
    CP 16
    JR C, .is_ok
    LD A, 1
    OR A
    RET
.is_ok:
    CALL GET_WORLD_PTR_BC
    LD A, (HL)
    OR A
    RET Z                   ; Sky
    CP 1
    RET Z                   ; Cave Air
    CP 8
    RET Z                   ; Leaves (walkable!)
    CP 9
    RET Z                   ; Torch (walkable!)
    LD A, 1
    OR A
    RET

GET_PL_COL_C:
    LD HL, (PL_WX)
    LD DE, 4
    ADD HL, DE
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD C, L
    RET

; ============================================================================
; HARDWARE SPRITES (CRAFTER, 8x8 TARGET CURSOR, SPARK, NIGHT ZOMBIE!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: Target Block Cursor (Bright Gold 11!)
    LD A, (CUR_TR)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_TC)
    LD HL, CAM_COL
    SUB (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 4            ; Pattern 1 (8x8 target bracket)
    LD (IY+3), 11
    LD DE, 4
    ADD IY, DE

    ; Sprite 1: Crafter Steve-86 (Bright Cyan/White!)
    LD A, (PL_WY)
    DEC A
    LD (IY+0), A
    ; screen_x = PL_WX - CAM_COL*8
    LD A, (CAM_COL)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    EX DE, HL
    LD HL, (PL_WX)
    OR A
    SBC HL, DE
    LD A, L
    LD (IY+1), A
    LD (IY+2), 0            ; Pattern 0
    LD A, (PL_SWORD)
    OR A
    LD A, 15                ; Bright White (Pickaxe)
    JR Z, .sh_c
    LD A, 7                 ; Glowing Cyan (Iron Sword!)
.sh_c:
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

    ; Sprite 2: Mining Break Spark
    LD A, (SPARK_TMR)
    OR A
    JR Z, .s_zm
    LD A, (SPARK_SY)
    DEC A
    LD (IY+0), A
    LD A, (SPARK_SX)
    LD (IY+1), A
    LD (IY+2), 12           ; Pattern 3 (Spark)
    LD (IY+3), 15
    LD DE, 4
    ADD IY, DE

.s_zm:
    ; Sprite 3: Night Zombie (if active & visible in viewport!)
    LD A, (ZOMB_TBL + 0)
    OR A
    JR Z, .s_end
    LD A, (ZOMB_TBL + 1)
    LD HL, CAM_COL
    SUB (HL)
    JR C, .s_end
    CP 31
    JR NC, .s_end
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD A, (ZOMB_TBL + 2)
    DEC A
    LD (IY+0), A
    LD (IY+2), 8            ; Pattern 2 (Zombie)
    LD (IY+3), 3            ; Bright Emerald Zombie!
    LD DE, 4
    ADD IY, DE
.s_end:
    LD (IY+0), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

; ============================================================================
; ULTRA-FAST DIRTY-ONLY 4x8 SANDBOX INVENTORY & CRAFTING CONSOLE
; ============================================================================
RENDER_HUD_DIRTY:
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .do_r17
    BIT 1, (HL)
    JP NZ, .do_r18
    BIT 2, (HL)
    JP NZ, .do_r20
    RET

.do_r17:
    RES 0, (HL)
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 59
    LDIR
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 18
    CALL FMT3_TO_DE
    LD A, (DAY_PHASE)
    OR A
    LD HL, STR_DAY
    JR Z, .dp_c
    CP 1
    LD HL, STR_DUSK
    JR Z, .dp_c
    LD HL, STR_NGT
.dp_c:
    LD DE, LINE_STR + 25
    LD BC, 6
    LDIR
    LD A, (PL_SWORD)
    OR A
    LD HL, STR_PICK
    JR Z, .sw_c
    LD HL, STR_SWRD
.sw_c:
    LD DE, LINE_STR + 39
    LD BC, 10
    LDIR
    LD HL, LINE_STR
    LD A, 48
    JP STREAM_STR4_PGT2

.do_r18:
    RES 1, (HL)
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 59
    LDIR
    LD A, (INV_WOOD)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 3
    CALL FMT2_TO_DE
    LD A, (INV_STONE)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 9
    CALL FMT2_TO_DE
    LD A, (INV_ORE)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 15
    CALL FMT2_TO_DE
    LD A, (INV_DIAM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 21
    CALL FMT2_TO_DE
    LD A, (INV_TORCH)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 27
    CALL FMT2_TO_DE
    LD A, (INV_BRICK)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 33
    CALL FMT2_TO_DE
    ; Selected placement block name
    LD A, (SEL_ITEM)
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, E                ; *6
    LD E, A
    LD D, 0
    LD HL, SEL_NAMES
    ADD HL, DE
    LD DE, LINE_STR + 42
    LD BC, 6
    LDIR
    LD HL, LINE_STR
    LD A, 80
    JP STREAM_STR4_PGT2

.do_r20:
    RES 2, (HL)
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
    LD A, 112
    JP STREAM_STR4_PGT2

STREAM_STR4_PGT2:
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
.ss_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .ss_sp
    INC HL
    LD E, A
    JR .ss_pk
.ss_sp:
    LD E, ' '
.ss_pk:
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
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    JR .ss_l

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    RET

ABS_A:
    BIT 7, A
    RET Z
    NEG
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
    LD BC, 7
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_MINE), A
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
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_MINE), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_BUILD), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_CRAFT), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .joy
    LD A, 1
    LD (K_RST), A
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
    LD (K_MINE), A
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
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_pl
    CP 4
    JR Z, .s_mn
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $50
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_pl:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $28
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
.s_mn:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 14
    SUB C
    LD E, A
    LD A, 6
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

TREE_COLS:  DB 6, 19, 28, 38, 48, 56
ORE_POS:
    DB 12, 11, 5,   13, 12, 5,   15, 11, 5,   25, 11, 5,   32, 12, 5
    DB 14, 13, 6,   20, 14, 6,   30, 14, 6,   40, 12, 5,   45, 14, 6

STR_DAY:    DB "DAY   "
STR_DUSK:   DB "SUNSET"
STR_NGT:    DB "NIGHT "
STR_PICK:   DB "PICKAXE   "
STR_SWRD:   DB "IRON SWORD"
SEL_NAMES:  DB "WOOD  ", "STONE ", "TORCH ", "BRICK "

TPL_R17:    DB "CRAFTWORLD 2D  HP:100%  [DAY   ]  TOOL:PICKAXE            ", 0
TPL_R18:    DB "WD:04 ST:04 OR:01 DM:00 TR:02 BR:02  SEL:[WOOD  ]         ", 0
STR_CTRL:   DB "L/R:MOVE U:JMP D:DIG [Z]:MINE [X]:BUILD [C]:CRAFT [R]:NEW ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:        DB "MINE TREES, STONE & ORE - CRAFT TOOLS & BUILD SHELTER!    ", 0
M_1:        DB "HARVESTED BLOCK!! RESOURCES ADDED TO YOUR PACK!           ", 0
M_2:        DB "MINED RARE ORE / DIAMOND VEIN!! PRESS [C] TO CRAFT!       ", 0
M_3:        DB "PLACED BLOCK!! SHAPE THE WORLD, BRIDGES & SHELTERS!       ", 0
M_4:        DB "CRAFTED UPGRADE!! IRON SWORD / BRICK WALL READY!          ", 0
M_5:        DB "NIGHT FALLS!! ZOMBIES EMERGE - FIGHT OR WALL UP!          ", 0
M_6:        DB "SLAIN NIGHT ZOMBIE!! LOOTED +1 IRON ORE!                  ", 0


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
    INCBIN "build/wave7_assets/m2_pgt.bin"
DATA_PCT:
    INCBIN "build/wave7_assets/m2_pct.bin"
DATA_PGT2:
    INCBIN "build/wave7_assets/m2_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave7_assets/m2_pct2.bin"
DATA_SGT:
    INCBIN "build/wave7_assets/m2_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave7_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave7_assets/font4x8_r.bin"
