#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-2 — MSX2-DOOM: E1M1 HANGAR 86 (build/pj06_doom_msx2.rom)
TRUE MSX2 (V9938 SCREEN 5: 256x212, 16 Custom 9-bit RGB Colors, 128KB VRAM, 32KB Flat ROM, ZERO Color Clash!):
  - Hardware Double-Buffered Page 0 <-> Page 1 Instant R#2 Page Flip (0% Tearing, 0% Flicker!)
  - 64-Column (4px wide x 1px exact vertical precision) 8-bit Register-Only DDA Raycaster
    + TRUE Per-Column Horizontal Texture Mapping (tex_u = 0..15) via V9938 Hardware HMMM Blitter!
  - 3-Band Hardware HMMV Perspective Depth-Shaded Ceiling & Floor (DOOM FLAT14 Blue Carpet & NUKAGE1 Toxic Green!)
  - TRUE Non-Repeating 256x64 Panoramic Phobos Skybox + Mountains + Martian Moon scrolling behind Start Window!
  - 8 Full 16-Color 64x128 DOOM Wall Textures (STARGR Bright/Shaded, STARTAN Bright/Shaded, BIGDOOR Caution Airlock,
    EXIT Glowing Emerald Reactor Switch, RED-KEY Flickering Hell Crimson Bricks, SHADOW Far Fog) in VRAM Page 2!
  - True 16-Color LMMM (TIMP Transparent) Z-Buffered 3D Sprites (Close 32x32 + Far 16x16 LOD: Cyber-Imp + Charge,
    Toxic Barrel, Explosion FX, Medkit, Shell Box, Red Keycard, 3D Fireball) + 48x48 16-Color Weapons + Muzzle Flash!
  - Authentic 1993 DOOM STBAR Riveted Steel Status Bar + 16-Color 32x40 5-Expression DOOMGUY Portrait + PSG E1M1 Riff!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def make_doom_msx2_z80():
    return COMMON_HDR + r"""
; --- MSX2 V9938 Extra Hardware Ports ---
VDP_PAL     EQU $9A         ; Palette data port (R#16 auto-inc)
VDP_IND     EQU $9B         ; Indirect register port (R#17 auto-inc)

; ============================================================================
; RAM MEMORY MAP ($C000..$D2FF) — MSX2-DOOM SCREEN 5 ENGINE!
; ============================================================================
; 128B Scanline Buffer for Boot-Time RLE Unpack + HUD Font Strip Rendering
LINE_BUF        EQU $C200   ; $C200..$C27F (page-aligned low byte $00..$7F!)

; Page-Aligned 16x16 Dynamic E1M1 Grid Map (256B: cell = RAM_MAP[(y<<4)|x]!)
RAM_MAP         EQU $C800   ; $C800..$C8FF
PG_MAP          EQU $C8

; Per-Column 1/16-Cell Perpendicular Depth Buffer (64B for 64 crisp 4px columns!)
ZBUF            EQU $C900   ; $C900..$C93F (64B)

; 3D Things Table (10 things x 12B = 120B at $CE00..$CE77):
;   +0: type (0=dead, 1=Barrel, 2=Imp, 3=Fireball, 4=RedKey, 5=Medkit, 6=Ammo, 7=ExplosionFX)
;   +1..2: x (u16 8.8), +3..4: y (u16 8.8), +5: z_off, +6: hp, +7: timer/charge,
;   +8: flash, +9: vx (s8), +10: vy (s8), +11: flags
THING_TBL       EQU $CE00   ; $CE00..$CE77

; Dummy RAM_PNT symbol required by COMMON_TAIL
RAM_PNT         EQU $CF00

; Engine State Variables ($D100..$D2FF)
V_FRAME         EQU $D100
G_MODE          EQU $D101   ; 0=PLAY, 1=VICTORY, 2=DEAD
MAP_MODE        EQU $D102   ; 0=3D VIEW, 1=16x16 MINIMAP
PL_SEC          EQU $D103   ; 0..5 (S0..S5)
PL_X            EQU $D104   ; u16 (8.8 cell)
PL_Y            EQU $D106   ; u16 (8.8 cell)
PL_ANG          EQU $D108   ; u8 (0=North/+Y, 64=East/+X)
CUR_SIN         EQU $D10A   ; s8
CUR_COS         EQU $D10B   ; s8

PL_HP           EQU $D10C   ; 0..100
PL_AMMO         EQU $D10E   ; 0..99
PL_WEAP         EQU $D10F   ; 0=PISTOL, 1=SHOTGUN, 2=CHAINGUN
PL_KEYS         EQU $D110   ; b0=RED KEY
PL_KILLS        EQU $D111
PL_ITEMS        EQU $D112   ; 0..3
WALK_BOB        EQU $D113
FLASH_TMR       EQU $D114
RECOIL_TMR      EQU $D115
PAIN_TMR        EQU $D116
GRIN_TMR        EQU $D117
PICK_TMR        EQU $D118
FACE_ID         EQU $D119   ; 0=CENTER, 1=LEFT, 2=RIGHT, 3=GRIN, 4=PAIN
FACE_P0         EQU $D11A   ; Last DOOMGUY face stamped on Page 0
FACE_P1         EQU $D11B   ; Last DOOMGUY face stamped on Page 1

DOOR_STATE      EQU $D11C   ; 0=CLOSED, 2=OPEN
FLICKER_ON      EQU $D11D
MSG_ID          EQU $D11E
BACK_PAGE       EQU $D11F   ; Current hidden draw page (0 or 1)!
HUD_DIRTY_P0    EQU $D120   ; b0=Left, b1=Right, b2=Msg for Page 0
HUD_DIRTY_P1    EQU $D121   ; b0=Left, b1=Right, b2=Msg for Page 1
AIM_LOCK        EQU $D122   ; 1 if Barrel/Imp centered in Crosshair!
MUS_STEP        EQU $D123
SFX_TMR         EQU $D124
SFX_TYPE        EQU $D125

K_L             EQU $D130
K_R             EQU $D131
K_U             EQU $D132
K_D             EQU $D133
K_SL            EQU $D134
K_SR            EQU $D135
K_FIRE          EQU $D136
K_USE           EQU $D137
K_WEAP          EQU $D138
K_MAP           EQU $D139
K_RST           EQU $D13A
OLD_USE         EQU $D13B
OLD_WEAP        EQU $D13C
OLD_MAP         EQU $D13D
OLD_RST         EQU $D13E

; 64-Column 8-Bit DDA + Texture Mapping Scratch ($D150..$D17F)
COL_X           EQU $D150   ; 0..63
RAY_DX          EQU $D151   ; s8
RAY_DY          EQU $D152   ; s8
STEP_X          EQU $D153   ; s8 (+1 or -1)
STEP_Y          EQU $D154   ; s8 (+16 or -16)
DD_X            EQU $D156   ; u8
DD_Y            EQU $D157   ; u8
SIDE_X          EQU $D158   ; u8
SIDE_Y          EQU $D159   ; u8
HIT_DIST        EQU $D15A   ; u8
HIT_CELL        EQU $D160   ; u8 (4..9)
HIT_SIDE        EQU $D161   ; 0=X-wall (E/W), 1=Y-wall (N/S)
D_PERP          EQU $D163   ; u8 (1..255, 16=1.0 cell)
HALF_H          EQU $D164   ; u8 (2..64 px)
TEX_U_PX        EQU $D165   ; u8 (0, 4, 8, ..., 60)
START_POS       EQU $D168   ; u8
START_FLR       EQU $D169   ; u8 (0=Blue Carpet, 1=Nukage)

; V9938 Command Register Buffer (15B: R#32..R#46!)
CMD_BUF         EQU $D180   ; $D180..$D18E
CMD_SX          EQU $D180   ; u16 (R#32, R#33)
CMD_SY          EQU $D182   ; u16 (R#34, R#35)
CMD_DX          EQU $D184   ; u16 (R#36, R#37)
CMD_DY          EQU $D186   ; u16 (R#38, R#39)
CMD_NX          EQU $D188   ; u16 (R#40, R#41)
CMD_NY          EQU $D18A   ; u16 (R#42, R#43)
CMD_CLR         EQU $D18C   ; u8  (R#44)
CMD_ARG         EQU $D18D   ; u8  (R#45)
CMD_OP          EQU $D18E   ; u8  (R#46)

; Sprite, HUD Font & Gameplay Scratch
SPR_PASS        EQU $D19C   ; 0=Far 16x16 LOD, 1=Close 32x32 LOD
SPR_SX          EQU $D1A2
SPR_SY          EQU $D1A3
SPR_Z           EQU $D1A4
SPR_SRC_X       EQU $D1A5
SPR_SRC_Y       EQU $D1A6   ; low byte (Page 3 = +768 -> hi=3!)
SPR_SZ          EQU $D1A7   ; 16 or 32
WEAP_DMG        EQU $D1A9
MOVE_DX         EQU $D1AA   ; s8
MOVE_DY         EQU $D1AB   ; s8
AIM_CONE        EQU $D1AC
TXT_X           EQU $D1AD   ; u8 (even X in 0..254)
TXT_Y           EQU $D1AE   ; u8 (local Y in 0..211)
TXT_FG          EQU $D1AF   ; color 1..15
TXT_BG          EQU $D1B0   ; color 0..15
TXT_PAGE        EQU $D1B1   ; 0 or 1
TMP_0           EQU $D1B4
TMP_1           EQU $D1B5
TMP_2           EQU $D1B6   ; s16 u
TMP_3           EQU $D1B7
NEW_X           EQU $D1B8   ; u16
NEW_Y           EQU $D1BA   ; u16
TXT_LUT         EQU $D1C0   ; 4B aligned ($D1C0..$D1C3): 2px FG/BG pack LUT
TXT_STR         EQU $D1C4   ; u16: string start ptr
TXT_FBASE       EQU $D1C6   ; u16: DATA_FONT4 + row_idx
LINE_STR        EQU $D200

; Page-Aligned Fast Math LUTs ($8000..$89FF)
PG_SIN          EQU $80     ; 256B
PG_COS          EQU $81     ; 256B
PG_DD8          EQU $82     ; 128B (8-bit DDA delta_dist: 1.0 cell = 16 units!)
PG_SQ_LO        EQU $84     ; 512B ($8400..$85FF)
PG_SQ_HI        EQU $86     ; 512B ($8600..$87FF)
PG_HALFH        EQU $88     ; 256B (half_h 2..64 in exact 1px units!)
PG_SPR_RECIP    EQU $89     ; 256B (min(255, round(1024/z)))

    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI
    ; Switch to MSX2 SCREEN 5 (256x212, 16 colors out of 512!)
    LD A, 5
    CALL CHGMOD
    DI
    LD B, $06               ; R#0 = Graphic 4 (SCREEN 5)
    LD C, 0
    CALL VDP_WR_REG
    LD B, $62               ; R#1 = Display ON, VBLANK INT ON
    LD C, 1
    CALL VDP_WR_REG
    LD B, $1F               ; R#2 = Page 0 displayed initially
    LD C, 2
    CALL VDP_WR_REG
    LD B, $00               ; R#7 = Black backdrop
    LD C, 7
    CALL VDP_WR_REG
    LD B, $0A               ; R#8 = HW Sprites OFF (all 16-color sprites via crisp LMMM!), Color 0 transparent
    LD C, 8
    CALL VDP_WR_REG
    LD B, $80               ; R#9 = 212 vertical lines, NTSC 60Hz, non-interlaced!
    LD C, 9
    CALL VDP_WR_REG

    ; Upload Custom 16-Color 9-bit RGB DOOM E1M1 Palette (R#16 = 0 -> 32B to Port $9A!)
    LD B, 0
    LD C, 16
    CALL VDP_WR_REG
    LD HL, DATA_PAL32
    LD C, VDP_PAL
    LD B, 32
    OTIR

    ; Unpack 16-Color Wall Texture Atlas -> VRAM Page 2 ($10000..$17FFF, R#14 = 4)!
    LD HL, DATA_PAGE2_RLE
    LD A, 4
    CALL UNPACK_RLE_TO_VRAM

    ; Unpack Panoramic Phobos Skybox + DOOMGUY + Weapons + 3D Sprites -> VRAM Page 3 ($18000..$1FFFF, R#14 = 6)!
    LD HL, DATA_PAGE3_RLE
    LD A, 6
    CALL UNPACK_RLE_TO_VRAM

    ; Reset R#14 = 0 & R#15 = 0 cleanly before enabling interrupts!
    LD B, 0
    LD C, 14
    CALL VDP_WR_REG
    LD B, 0
    LD C, 15
    CALL VDP_WR_REG
    EI

    ; Paint Authentic 1993 DOOM Riveted Steel Bezel & STBAR onto BOTH Page 0 & Page 1!
    XOR A
    CALL INIT_STBAR_PAGE_A
    LD A, 1
    CALL INIT_STBAR_PAGE_A

    CALL PSG_INIT
    CALL INIT_LEVEL

; ============================================================================
; MAIN LOOP — MSX2 HARDWARE DOUBLE-BUFFERED 64-COL TEXTURED DOOM!!
; ============================================================================
MAIN_LOOP:
    LD HL, V_FRAME
    INC (HL)

    CALL READ_INPUTS
    CALL GAME_UPDATE
    CALL AUDIO_UPDATE

    LD A, (MAP_MODE)
    OR A
    JR NZ, .do_map
    CALL CLEAR_VIEWPORT_3D
    CALL RENDER_DDA_MSX2
    CALL RENDER_SPRITES_MSX2
    JR .do_hud
.do_map:
    CALL RENDER_MINIMAP_MSX2
.do_hud:
    CALL UPDATE_BEZEL_FLASH_BP
    CALL UPDATE_STBAR_HUD_BP

    ; Wait for V9938 hardware blitter to finish, sync to exact VBLANK, then INSTANT R#2 Page Flip (24T -> ZERO TEARING!)
    CALL VDP_WAIT_CE
    HALT
    CALL FLIP_MSX2_PAGE
    JP MAIN_LOOP

; Instant Hardware Page Flip: Display BACK_PAGE via R#2 ($1F or $3F), then toggle BACK_PAGE!
FLIP_MSX2_PAGE:
    LD A, (BACK_PAGE)
    OR A
    LD B, $1F               ; Show Page 0
    JR Z, .fp_wr
    LD B, $3F               ; Show Page 1
.fp_wr:
    LD C, 2
    DI
    CALL VDP_WR_REG
    EI
    LD A, (BACK_PAGE)
    XOR 1
    LD (BACK_PAGE), A
    RET

; ============================================================================
; V9938 HARDWARE BLITTER & SCANLINE-RLE VRAM UNPACKER
; ============================================================================
; Wait until V9938 S#2 bit 0 (CE) == 0, ALWAYS restoring R#15 = 0 inside DI!
VDP_WAIT_CE:
    DI
    LD A, 2
    OUT (VDP_CTRL), A
    LD A, $8F               ; R#15 = 2 (S#2)
    OUT (VDP_CTRL), A
.vw:
    IN A, (VDP_CTRL)
    AND 1
    JR NZ, .vw
    XOR A
    OUT (VDP_CTRL), A
    LD A, $8F               ; CRITICAL: restore R#15 = 0 before EI!
    OUT (VDP_CTRL), A
    EI
    RET

; Execute 15-byte VDP command in CMD_BUF ($D180..$D18E) via R#17 auto-inc Port $9B!
VDP_EXEC_CMD:
    DI
    LD A, 2
    OUT (VDP_CTRL), A
    LD A, $8F
    OUT (VDP_CTRL), A
.vx_w:
    IN A, (VDP_CTRL)
    AND 1
    JR NZ, .vx_w
    XOR A
    OUT (VDP_CTRL), A
    LD A, $8F
    OUT (VDP_CTRL), A
    LD A, 32                ; R#17 = 32 (auto-inc from R#32!)
    OUT (VDP_CTRL), A
    LD A, $91
    OUT (VDP_CTRL), A
    LD HL, CMD_BUF
    LD C, VDP_IND
    LD B, 15
    OTIR
    EI
    RET

; Helper: Issue HMMV rectangle on current BACK_PAGE!
; Input: CMD_DX, CMD_DY(lo), CMD_NX, CMD_NY, CMD_CLR already set (sets DY_HI=BACK_PAGE, ARG=0, OP=$C0)
EXEC_HMMV_BP:
    LD A, (BACK_PAGE)
    LD (CMD_DY + 1), A
    XOR A
    LD (CMD_ARG), A
    LD A, $C0               ; HMMV!
    LD (CMD_OP), A
    JP VDP_EXEC_CMD

; Unpack Scanline-Aware Byte-RLE (HL) straight into VRAM page starting at 16KB bank A (4 or 6)!
;   $00       = EOF
;   $80, N    = Repeat previous 128B LINE_BUF N times via OTIR!
;   $01..$7F  = Literal run N bytes into LINE_BUF
;   $81..$FF  = Repeat run (b & $7F) + 2 copies of next byte into LINE_BUF
UNPACK_RLE_TO_VRAM:
    LD B, A
    LD C, 14
    CALL VDP_WR_REG         ; R#14 = start bank
    XOR A
    OUT (VDP_CTRL), A
    LD A, $40               ; addr = $0000 write mode!
    OUT (VDP_CTRL), A

.ur_line:
    LD A, (HL)
    INC HL
    OR A
    RET Z                   ; $00 = EOF!
    CP $80
    JR NZ, .ur_dec

    ; $80, N: Repeat previous 128B LINE_BUF N times straight to VDP_DATA!
    LD A, (HL)
    INC HL
    PUSH HL
    LD D, A
.ur_rep:
    LD HL, LINE_BUF
    LD C, VDP_DATA
    LD B, 128
    OTIR
    DEC D
    JR NZ, .ur_rep
    POP HL
    JR .ur_line

.ur_dec:
    ; Decode 128B scanline into LINE_BUF ($C200..$C27F -> ends when E == $80!)
    LD DE, LINE_BUF
.ur_tok:
    BIT 7, A
    JR NZ, .ur_rle
    ; Literal run of A bytes (1..127)
    LD B, A
.ur_lit:
    LD A, (HL)
    INC HL
    LD (DE), A
    INC E
    DJNZ .ur_lit
    JR .ur_chk
.ur_rle:
    ; Repeat run of (A & $7F) + 2 copies of (HL)
    AND $7F
    ADD A, 2
    LD B, A
    LD A, (HL)
    INC HL
.ur_rlp:
    LD (DE), A
    INC E
    DJNZ .ur_rlp
.ur_chk:
    LD A, E
    CP 128
    JR Z, .ur_flush
    LD A, (HL)
    INC HL
    JR .ur_tok

.ur_flush:
    PUSH HL
    LD HL, LINE_BUF
    LD C, VDP_DATA
    LD B, 128
    OTIR
    POP HL
    JR .ur_line

; ============================================================================
; AUTHENTIC 1993 DOOM RIVETED STEEL STBAR + BEZEL (DRAWN ON BOTH PAGE 0 & 1!)
; ============================================================================
INIT_STBAR_PAGE_A:
    LD (BACK_PAGE), A
    LD (TXT_PAGE), A

    ; 1) Clear entire 256x212 page to Black ($00)
    LD HL, 0
    LD (CMD_DX), HL
    LD (CMD_DY), HL
    LD HL, 256
    LD (CMD_NX), HL
    LD HL, 212
    LD (CMD_NY), HL
    XOR A
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; 2) Top & Bottom Sleek Gunmetal Viewport Frame (Y=0..11, Y=140..147)
    LD HL, 0
    LD (CMD_DX), HL
    LD HL, 256
    LD (CMD_NX), HL
    LD A, 10
    LD (CMD_DY), A
    LD HL, 2
    LD (CMD_NY), HL
    LD A, $44               ; Bright steel top rim!
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    LD A, 140
    LD (CMD_DY), A
    LD HL, 2
    LD (CMD_NY), HL
    LD A, $44               ; Bright steel bottom rim!
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; 3) Iconic Riveted Steel DOOM STBAR Body (Y=148..211, 64px tall!)
    LD A, 148
    LD (CMD_DY), A
    LD HL, 2
    LD (CMD_NY), HL
    LD A, $44               ; Chrome top bar highlight
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    LD A, 150
    LD (CMD_DY), A
    LD HL, 62
    LD (CMD_NY), HL
    LD A, $33               ; Mid UAC Steel STBAR body!
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; 4) Recessed Black Status Wells (Left Stats, Center DOOMGUY Frame, Right Stats, Bottom Msg/Ctrl!)
    ; Left Well: X=4..107 (104px), Y=152..193 (42px)
    LD HL, 4
    LD (CMD_DX), HL
    LD HL, 104
    LD (CMD_NX), HL
    LD A, 152
    LD (CMD_DY), A
    LD HL, 42
    LD (CMD_NY), HL
    LD A, $11               ; Deep dark well!
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Center DOOMGUY Bezel: X=110..145 (36px), Y=151..194 (44px)
    LD HL, 110
    LD (CMD_DX), HL
    LD HL, 36
    LD (CMD_NX), HL
    LD A, 151
    LD (CMD_DY), A
    LD HL, 44
    LD (CMD_NY), HL
    LD A, $22
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Right Well: X=148..251 (104px), Y=152..193 (42px)
    LD HL, 148
    LD (CMD_DX), HL
    LD HL, 104
    LD (CMD_NX), HL
    LD A, 152
    LD (CMD_DY), A
    LD HL, 42
    LD (CMD_NY), HL
    LD A, $11
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Bottom Console Strip (Message + Controls): X=4..251 (248px), Y=195..210 (16px)
    LD HL, 4
    LD (CMD_DX), HL
    LD HL, 248
    LD (CMD_NX), HL
    LD A, 195
    LD (CMD_DY), A
    LD HL, 16
    LD (CMD_NY), HL
    LD A, $11
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Static Controls Line at X=8, Y=203 (Cyan-White 15 on Dark Well 1!)
    CALL VDP_WAIT_CE
    LD A, 8
    LD (TXT_X), A
    LD A, 203
    LD (TXT_Y), A
    LD A, 15
    LD (TXT_FG), A
    LD A, 1
    LD (TXT_BG), A
    LD HL, STR_CTRL
    CALL DRAW_STR4_S5

    ; Static Title Strip on Top Bezel (Y=1, X=24, Gold 10 on Black 0!)
    LD A, 24
    LD (TXT_X), A
    LD A, 1
    LD (TXT_Y), A
    LD A, 10
    LD (TXT_FG), A
    XOR A
    LD (TXT_BG), A
    LD HL, STR_TOP_HDR
    CALL DRAW_STR4_S5

    ; Stamp initial Center DOOMGUY Portrait (32x40 from Page 3 X=0, Y=832 -> X=112, Y=153!)
    XOR A
    CALL STAMP_DOOMGUY_BP
    RET

; Stamp 32x40 16-Color DOOMGUY Portrait A (0..4) onto current BACK_PAGE via ONE V9938 HMMM!
STAMP_DOOMGUY_BP:
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; expr * 32 (0, 32, 64, 96, 128)
    LD L, A
    LD H, 0
    LD (CMD_SX), HL
    LD HL, 768 + 64         ; Page 3 Y=64 -> 832!
    LD (CMD_SY), HL
    LD HL, 112
    LD (CMD_DX), HL
    LD A, 153
    LD (CMD_DY), A
    LD A, (BACK_PAGE)
    LD (CMD_DY + 1), A
    LD HL, 32
    LD (CMD_NX), HL
    LD HL, 40
    LD (CMD_NY), HL
    XOR A
    LD (CMD_ARG), A
    LD A, $D0               ; HMMM!
    LD (CMD_OP), A
    JP VDP_EXEC_CMD

; Pain/Pickup Rim Flash on current BACK_PAGE (2px top/bottom steel bevel!)
UPDATE_BEZEL_FLASH_BP:
    LD A, (PAIN_TMR)
    OR A
    JR Z, .ub_pk
    LD A, $99               ; BRIGHT HELL RED PAIN FLASH!
    JR .ub_dr
.ub_pk:
    LD A, (PICK_TMR)
    OR A
    JR Z, .ub_nm
    LD A, $AA               ; BLAZING GOLD PICKUP FLASH!
    JR .ub_dr
.ub_nm:
    LD A, $44               ; Normal Brushed Steel Rim
.ub_dr:
    LD (CMD_CLR), A
    LD HL, 0
    LD (CMD_DX), HL
    LD HL, 256
    LD (CMD_NX), HL
    LD HL, 2
    LD (CMD_NY), HL
    LD A, 10
    LD (CMD_DY), A
    CALL EXEC_HMMV_BP
    LD A, 140
    LD (CMD_DY), A
    JP EXEC_HMMV_BP

; ============================================================================
; ULTRA-FAST 8-SCANLINE OTIR 4x8 TEXT RENDERER TO SCREEN 5 VRAM (ZERO SPIKE!)
; ============================================================================
; Input: HL=null-term string (<=64 chars), (TXT_X)=even X, (TXT_Y)=Y, (TXT_FG), (TXT_BG), (TXT_PAGE)=0 or 1
DRAW_STR4_S5:
    PUSH IX
    LD (TXT_STR), HL
    ; Precompute 4-entry 2-pixel nibble LUT at $D1C0..$D1C3
    LD A, (TXT_BG)
    LD B, A
    RLCA
    RLCA
    RLCA
    RLCA
    LD C, A                 ; C = BG << 4
    OR B
    LD (TXT_LUT + 0), A     ; 00 = BG|BG
    LD A, (TXT_FG)
    LD D, A
    OR C
    LD (TXT_LUT + 1), A     ; 01 = BG|FG
    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    LD C, A                 ; C = FG << 4
    OR B
    LD (TXT_LUT + 2), A     ; 10 = FG|BG
    LD A, C
    OR D
    LD (TXT_LUT + 3), A     ; 11 = FG|FG

    CALL VDP_WAIT_CE
    LD HL, DATA_FONT4
    LD (TXT_FBASE), HL
    LD A, (TXT_Y)
    LD (TMP_0), A           ; current scanline Y
    LD A, 8
    LD (TMP_1), A           ; 8 scanlines total!

.ds_row:
    LD HL, (TXT_STR)
    PUSH HL
    POP IX
    LD HL, (TXT_FBASE)
    LD B, H
    LD C, L
    LD DE, LINE_BUF         ; E = 0..120 (packed bytes for this scanline)
.ds_ch:
    LD A, (IX+0)
    OR A
    JR Z, .ds_flush
    INC IX
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, BC              ; HL = DATA_FONT4 + (ch-32)*8 + row
    LD A, (HL)
    RLCA
    RLCA
    PUSH AF
    AND 3
    OR $C0
    LD L, A
    LD H, $D1
    LD A, (HL)
    LD (DE), A
    INC E
    POP AF
    RLCA
    RLCA
    AND 3
    OR $C0
    LD L, A
    LD A, (HL)
    LD (DE), A
    INC E
    JR .ds_ch

.ds_flush:
    LD A, E
    OR A
    JR Z, .ds_done
    LD B, E                 ; exact OTIR byte count!
    LD A, (TMP_0)
    LD D, A                 ; D = scanline Y
    RLCA
    AND 1
    LD E, A
    LD A, (TXT_PAGE)
    ADD A, A
    OR E
    DI
    OUT (VDP_CTRL), A
    LD A, $8E               ; R#14 = bank
    OUT (VDP_CTRL), A
    LD A, D
    RRCA
    AND $80
    LD E, A
    LD A, (TXT_X)
    SRL A
    OR E
    OUT (VDP_CTRL), A       ; addr low
    LD A, D
    SRL A
    AND $3F
    OR $40
    OUT (VDP_CTRL), A       ; addr high
    LD HL, LINE_BUF
    LD C, VDP_DATA
    OTIR                    ; burst ENTIRE text scanline in ONE OTIR!
    EI

    LD HL, (TXT_FBASE)
    INC HL
    LD (TXT_FBASE), HL
    LD HL, TMP_0
    INC (HL)
    LD HL, TMP_1
    DEC (HL)
    JP NZ, .ds_row
.ds_done:
    POP IX
    RET

; ============================================================================
; INIT LEVEL — E1M1: HANGAR 86 MSX2 COMPLETE EDITION!
; ============================================================================
INIT_LEVEL:
    LD HL, DATA_MAP256
    LD DE, RAM_MAP
    LD BC, 256
    LDIR

    LD HL, INIT_THINGS
    LD DE, THING_TBL
    LD BC, 120
    LDIR

    XOR A
    LD (G_MODE), A
    LD (MAP_MODE), A
    LD (PL_SEC), A
    LD (PL_KEYS), A
    LD (PL_KILLS), A
    LD (PL_ITEMS), A
    LD (WALK_BOB), A
    LD (FLASH_TMR), A
    LD (RECOIL_TMR), A
    LD (PAIN_TMR), A
    LD (GRIN_TMR), A
    LD (PICK_TMR), A
    LD (FACE_ID), A
    LD (FACE_P0), A
    LD (FACE_P1), A
    LD (DOOR_STATE), A
    LD (FLICKER_ON), A
    LD (MSG_ID), A
    LD (MUS_STEP), A
    LD (SFX_TMR), A
    LD (AIM_LOCK), A
    LD A, 1
    LD (BACK_PAGE), A       ; Page 0 displayed, draw first frame onto Page 1!

    LD HL, $0780
    LD (PL_X), HL
    LD HL, $0200
    LD (PL_Y), HL
    LD A, 240
    LD (PL_ANG), A
    LD A, 100
    LD (PL_HP), A
    LD A, 36
    LD (PL_AMMO), A
    LD A, 1                 ; Start with Iconic 16-Color PUMP SHOTGUN!
    LD (PL_WEAP), A

    LD A, $07
    LD (HUD_DIRTY_P0), A
    LD (HUD_DIRTY_P1), A
    RET

; Helper: mark HUD dirty bits in A on BOTH Page 0 & Page 1!
MARK_HUD_BOTH:
    LD B, A
    LD HL, HUD_DIRTY_P0
    LD A, (HL)
    OR B
    LD (HL), A
    INC HL                  ; HUD_DIRTY_P1
    LD A, (HL)
    OR B
    LD (HL), A
    RET

; ============================================================================
; GAME UPDATE — SMOOTH CONTROLS, 4-CORNER COLLISION, KEYCARD DOOR & IMP AI!
; ============================================================================
GAME_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .gu_m
    JP INIT_LEVEL

.gu_m:
    LD A, (K_MAP)
    LD HL, OLD_MAP
    CALL EDGE_KEY
    OR A
    JR Z, .gu_chk
    LD A, (MAP_MODE)
    XOR 1
    LD (MAP_MODE), A
    LD A, 1
    CALL PLAY_SFX

.gu_chk:
    LD A, (G_MODE)
    OR A
    RET NZ

    LD A, (FLASH_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (FLASH_TMR), A
.t1:
    LD A, (RECOIL_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (RECOIL_TMR), A
.t2:
    LD A, (PAIN_TMR)
    OR A
    JR Z, .t3
    DEC A
    LD (PAIN_TMR), A
.t3:
    LD A, (GRIN_TMR)
    OR A
    JR Z, .t4
    DEC A
    LD (GRIN_TMR), A
.t4:
    LD A, (PICK_TMR)
    OR A
    JR Z, .t5
    DEC A
    LD (PICK_TMR), A
.t5:
    LD A, (V_FRAME)
    AND 31
    CP 4
    JR Z, .fl_on
    CP 5
    JR Z, .fl_on
    CP 14
    JR Z, .fl_on
    CP 23
    JR Z, .fl_on
    XOR A
    JR .fl_st
.fl_on:
    LD A, 1
.fl_st:
    LD (FLICKER_ON), A

    ; Smooth Turning [LEFT / RIGHT]: +-5/frame
    LD A, (K_L)
    OR A
    JR Z, .tr_r
    LD A, (PL_ANG)
    SUB 5
    LD (PL_ANG), A
    JR .mv_go
.tr_r:
    LD A, (K_R)
    OR A
    JR Z, .mv_go
    LD A, (PL_ANG)
    ADD A, 5
    LD (PL_ANG), A

.mv_go:
    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    ; Smooth Movement (+-31 sub-units = 0.12 cell/frame!)
    LD BC, 0
    LD A, (K_U)
    OR A
    JR Z, .mv_bk
    LD A, (CUR_SIN)
    SRA A
    SRA A
    LD B, A
    LD A, (CUR_COS)
    SRA A
    SRA A
    LD C, A
    JR .mv_st
.mv_bk:
    LD A, (K_D)
    OR A
    JR Z, .mv_st
    LD A, (CUR_SIN)
    SRA A
    SRA A
    NEG
    LD B, A
    LD A, (CUR_COS)
    SRA A
    SRA A
    NEG
    LD C, A

.mv_st:
    LD A, (K_SL)
    OR A
    JR Z, .mv_sr
    LD A, (CUR_COS)
    SRA A
    SRA A
    NEG
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    ADD A, C
    LD C, A
    JR .mv_ap
.mv_sr:
    LD A, (K_SR)
    OR A
    JR Z, .mv_ap
    LD A, (CUR_COS)
    SRA A
    SRA A
    ADD A, B
    LD B, A
    LD A, (CUR_SIN)
    SRA A
    SRA A
    NEG
    ADD A, C
    LD C, A

.mv_ap:
    LD A, B
    OR C
    JR Z, .act_keys
    LD HL, WALK_BOB
    INC (HL)
    CALL MOVE_WITH_SLIDE_BC
    CALL UPDATE_SECTOR_ID

.act_keys:
    LD A, (K_WEAP)
    LD HL, OLD_WEAP
    CALL EDGE_KEY
    OR A
    JR Z, .ak_use
    LD A, (PL_WEAP)
    INC A
    CP 3
    JR C, .wp_s
    XOR A
.wp_s:
    LD (PL_WEAP), A
    LD A, 1
    CALL MARK_HUD_BOTH
    LD A, 1
    CALL PLAY_SFX

.ak_use:
    LD A, (K_USE)
    LD HL, OLD_USE
    CALL EDGE_KEY
    OR A
    JR Z, .ak_fire
    CALL TRY_USE_ACTION

.ak_fire:
    LD A, (K_FIRE)
    OR A
    JR Z, .upd_th
    LD A, (RECOIL_TMR)
    OR A
    JR NZ, .upd_th
    LD A, (PL_AMMO)
    OR A
    JR Z, .upd_th
    CALL FIRE_WEAPON

.upd_th:
    CALL UPDATE_THINGS_AI
    CALL UPDATE_DOOMGUY_FACE
    RET

UPDATE_SECTOR_ID:
    LD A, (PL_Y + 1)
    CP 5
    JR C, .us_0
    CP 8
    JR C, .us_1
    LD A, (PL_X + 1)
    CP 5
    JR C, .us_3
    CP 11
    JR Z, .us_4
    JR NC, .us_5
    LD A, 2
    JR .us_wr
.us_0:
    XOR A
    JR .us_wr
.us_1:
    LD A, 1
    JR .us_wr
.us_3:
    LD A, 3
    JR .us_wr
.us_4:
    LD A, 4
    JR .us_wr
.us_5:
    LD A, 5
.us_wr:
    LD HL, PL_SEC
    CP (HL)
    RET Z
    LD (HL), A
    LD A, 2
    JP MARK_HUD_BOTH

; ============================================================================
; AIRTIGHT 4-CORNER GRID COLLISION (R = 0.25 CELL) + X/Y WALL SLIDING!
; ============================================================================
MOVE_WITH_SLIDE_BC:
    LD A, B
    LD (MOVE_DX), A
    LD A, C
    LD (MOVE_DY), A
    CALL TRY_MOVE_PLAYER_BC
    OR A
    RET Z
    LD A, (MOVE_DX)
    OR A
    JR Z, .sl_y
    LD B, A
    LD C, 0
    CALL TRY_MOVE_PLAYER_BC
    OR A
    RET Z
.sl_y:
    LD A, (MOVE_DY)
    OR A
    RET Z
    LD B, 0
    LD C, A
    JP TRY_MOVE_PLAYER_BC

TRY_MOVE_PLAYER_BC:
    LD A, B
    CALL SIGN_EXT_DE
    LD HL, (PL_X)
    ADD HL, DE
    LD (NEW_X), HL
    LD A, C
    CALL SIGN_EXT_DE
    LD HL, (PL_Y)
    ADD HL, DE
    LD (NEW_Y), HL

    LD HL, (NEW_X)
    LD DE, 64
    ADD HL, DE
    LD B, H
    LD HL, (NEW_X)
    OR A
    SBC HL, DE
    LD C, H

    LD HL, (NEW_Y)
    ADD HL, DE
    LD D, H
    LD HL, (NEW_Y)
    LD A, L
    SUB 64
    LD A, H
    SBC A, 0
    LD E, A

    LD A, E
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR C
    LD L, A
    LD H, PG_MAP
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    LD A, E
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR B
    LD L, A
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR C
    LD L, A
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    OR B
    LD L, A
    LD A, (HL)
    CP 4
    JR NC, .tm_blk

    CALL CHECK_SOLID_THINGS
    OR A
    JR NZ, .tm_blk

    LD HL, (NEW_X)
    LD (PL_X), HL
    LD HL, (NEW_Y)
    LD (PL_Y), HL
    XOR A
    RET
.tm_blk:
    LD A, 1
    RET

CHECK_SOLID_THINGS:
    LD IX, THING_TBL
    LD B, 10
.cs_l:
    LD A, (IX+0)
    CP 1
    JR Z, .cs_t
    CP 2
    JR NZ, .cs_n
.cs_t:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (NEW_X)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cs_xp
    CP $FF
    JR NZ, .cs_n
    LD A, L
    NEG
    JR .cs_xc
.cs_xp:
    LD A, L
.cs_xc:
    CP 88
    JR NC, .cs_n
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (NEW_Y)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cs_yp
    CP $FF
    JR NZ, .cs_n
    LD A, L
    NEG
    JR .cs_yc
.cs_yp:
    LD A, L
.cs_yc:
    CP 88
    JR NC, .cs_n
    LD A, 1
    RET
.cs_n:
    LD DE, 12
    ADD IX, DE
    DJNZ .cs_l
    XOR A
    RET

; ============================================================================
; [X] USE: RED-KEYCARD-LOCKED AIRLOCK DOOR & EXIT REACTOR SWITCH!
; ============================================================================
TRY_USE_ACTION:
    LD A, (PL_SEC)
    CP 5
    JR NZ, .tu_dr
    LD A, 1
    LD (G_MODE), A
    LD A, 5
    LD (MSG_ID), A
    LD A, 40
    LD (GRIN_TMR), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 4
    CALL MARK_HUD_BOTH
    LD A, 4
    CALL PLAY_SFX
    RET
.tu_dr:
    CP 2
    JR Z, .tu_do
    CP 4
    JR Z, .tu_do
    LD A, 1
    LD (MSG_ID), A
    LD A, 4
    JP MARK_HUD_BOTH
.tu_do:
    LD A, (PL_KEYS)
    OR A
    JR NZ, .tu_ul
    LD A, 7
    LD (MSG_ID), A
    LD A, 4
    CALL MARK_HUD_BOTH
    LD A, 3
    CALL PLAY_SFX
    RET
.tu_ul:
    LD A, (DOOR_STATE)
    OR A
    RET NZ
    XOR A
    LD (RAM_MAP + 10*16 + 11), A
    LD (RAM_MAP + 11*16 + 11), A
    LD A, 2
    LD (DOOR_STATE), A
    LD A, 2
    LD (MSG_ID), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 4
    CALL MARK_HUD_BOTH
    LD A, 3
    CALL PLAY_SFX
    RET

; ============================================================================
; WEAPONS (PISTOL / WIDE PUMP SHOTGUN / RAPID CHAINGUN + EXPLOSION FX!)
; ============================================================================
FIRE_WEAPON:
    LD HL, PL_AMMO
    DEC (HL)
    LD A, 1
    CALL MARK_HUD_BOTH
    LD A, 3
    LD (FLASH_TMR), A
    LD A, (PL_WEAP)
    CP 1
    JR Z, .fw_sg
    CP 2
    JR Z, .fw_cg
    LD A, 6
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
    LD A, 2
    LD (AIM_CONE), A
    JR .fw_sfx
.fw_sg:
    LD A, 12
    LD (RECOIL_TMR), A
    LD A, 5
    LD (WEAP_DMG), A
    LD A, 1
    LD (AIM_CONE), A
    JR .fw_sfx
.fw_cg:
    LD A, 3
    LD (RECOIL_TMR), A
    LD A, 2
    LD (WEAP_DMG), A
    LD A, 2
    LD (AIM_CONE), A
.fw_sfx:
    LD A, 2
    CALL PLAY_SFX

    LD IX, THING_TBL
    LD B, 10
.fh_l:
    PUSH BC
    LD A, (IX+0)
    CP 1
    JR Z, .fh_chk
    CP 2
    JP NZ, .fh_nx
.fh_chk:
    CALL TRANSFORM_IX_TO_UZ
    BIT 7, D
    JP NZ, .fh_nx
    LD A, D
    OR A
    JP NZ, .fh_nx
    LD A, E
    CP 5
    JP C, .fh_nx
    ; Wall occlusion check at center column 32 (64-col ZBUF!)
    LD A, (ZBUF + 32)
    ADD A, 4
    JR NC, .fh_z1
    LD A, 255
.fh_z1:
    CP E
    JP C, .fh_nx
    LD A, H
    BIT 7, A
    JR Z, .fh_p
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.fh_p:
    LD A, H
    OR A
    JP NZ, .fh_nx
    LD A, (AIM_CONE)
    CP 1
    JR Z, .fh_wd
    LD A, L
    CP E
    JR NC, .fh_nx
    JR .fh_hit
.fh_wd:
    LD A, E
    ADD A, A
    JR C, .fh_hit
    CP L
    JR C, .fh_nx
.fh_hit:
    LD (IX+8), 6
    LD A, (WEAP_DMG)
    LD C, A
    LD A, (IX+6)
    SUB C
    JR C, .fh_kill
    JR Z, .fh_kill
    LD (IX+6), A
    JR .fh_nx
.fh_kill:
    CALL SPAWN_EXPLOSION_AT_IX
    LD A, (IX+0)
    LD (IX+0), 0
    CP 1
    JR Z, .fh_boom
    LD HL, PL_KILLS
    INC (HL)
    LD A, 24
    LD (GRIN_TMR), A
    LD A, 3
    LD (MSG_ID), A
    LD A, 6
    CALL MARK_HUD_BOTH
    LD A, 4
    CALL PLAY_SFX
    JR .fh_nx
.fh_boom:
    LD A, 4
    LD (MSG_ID), A
    LD A, 28
    LD (GRIN_TMR), A
    LD A, 6
    CALL MARK_HUD_BOTH
    LD A, 4
    CALL PLAY_SFX
    CALL SPLASH_BLAST_FROM_IX
.fh_nx:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .fh_l
    RET

SPAWN_EXPLOSION_AT_IX:
    LD IY, THING_TBL + 9*12
    LD (IY+0), 7
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD A, (IX+4)
    LD (IY+4), A
    LD (IY+7), 8
    RET

SPLASH_BLAST_FROM_IX:
    LD IY, THING_TBL
    LD B, 10
.sb_l:
    LD A, (IY+0)
    CP 2
    JR NZ, .sb_n
    LD L, (IY+1)
    LD H, (IY+2)
    LD E, (IX+1)
    LD D, (IX+2)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .sb_x
    NEG
.sb_x:
    CP 3
    JR NC, .sb_n
    LD L, (IY+3)
    LD H, (IY+4)
    LD E, (IX+3)
    LD D, (IX+4)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .sb_y
    NEG
.sb_y:
    CP 3
    JR NC, .sb_n
    LD (IY+0), 0
    LD HL, PL_KILLS
    INC (HL)
.sb_n:
    LD DE, 12
    ADD IY, DE
    DJNZ .sb_l
    RET

; ============================================================================
; DYNAMIC IMP AI + PICKUPS + EXPLOSION FX
; ============================================================================
UPDATE_THINGS_AI:
    LD IX, THING_TBL
    LD B, 10
.ut_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ut_n
    LD A, (IX+8)
    OR A
    JR Z, .ut_ty
    DEC (IX+8)
.ut_ty:
    LD A, (IX+0)
    CP 2
    JR Z, .ai_imp
    CP 3
    JP Z, .ai_fb
    CP 4
    JP Z, .ai_key
    CP 5
    JP Z, .ai_med
    CP 6
    JP Z, .ai_amo
    CP 7
    JP Z, .ai_exp
    JP .ut_n

.ai_imp:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .imp_tm
    LD A, (V_FRAME)
    AND 64
    LD DE, 6
    JR Z, .imp_mv
    LD DE, $FFFA
.imp_mv:
    LD L, (IX+1)
    LD H, (IX+2)
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
.imp_tm:
    INC (IX+7)
    LD A, (IX+7)
    CP 56
    JP C, .ut_n
    LD (IX+7), 0
    LD A, (THING_TBL + 8*12)
    OR A
    JP NZ, .ut_n
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .if_x
    NEG
.if_x:
    CP 5
    JP NC, .ut_n
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    LD A, H
    BIT 7, A
    JR Z, .if_y
    NEG
.if_y:
    CP 5
    JP NC, .ut_n

    LD IY, THING_TBL + 8*12
    LD (IY+0), 3
    LD A, (IX+1)
    LD (IY+1), A
    LD A, (IX+2)
    LD (IY+2), A
    LD A, (IX+3)
    LD (IY+3), A
    LD A, (IX+4)
    LD (IY+4), A
    LD (IY+7), 32
    LD HL, (PL_X)
    LD E, (IX+1)
    LD D, (IX+2)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD (IY+9), L
    LD HL, (PL_Y)
    LD E, (IX+3)
    LD D, (IX+4)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD (IY+10), L
    JP .ut_n

.ai_fb:
    LD A, (IX+9)
    CALL SIGN_EXT_DE
    LD L, (IX+1)
    LD H, (IX+2)
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
    LD A, (IX+10)
    CALL SIGN_EXT_DE
    LD L, (IX+3)
    LD H, (IX+4)
    ADD HL, DE
    LD (IX+3), L
    LD (IX+4), H
    DEC (IX+7)
    JR Z, .fb_die
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD A, 10
    LD (PAIN_TMR), A
    LD A, (PL_HP)
    SUB 10
    JR C, .pl_dead
    JR Z, .pl_dead
    LD (PL_HP), A
    LD A, 1
    CALL MARK_HUD_BOTH
    LD A, 4
    CALL PLAY_SFX
    JP .ut_n
.pl_dead:
    XOR A
    LD (PL_HP), A
    LD A, 2
    LD (G_MODE), A
    LD A, 9
    LD (MSG_ID), A
    LD A, 5
    CALL MARK_HUD_BOTH
    JP .ut_n
.fb_die:
    LD (IX+0), 0
    JP .ut_n

.ai_key:
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD A, 1
    LD (PL_KEYS), A
    LD HL, PL_ITEMS
    INC (HL)
    LD A, 28
    LD (GRIN_TMR), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 6
    LD (MSG_ID), A
    LD A, 6
    CALL MARK_HUD_BOTH
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_med:
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD HL, PL_ITEMS
    INC (HL)
    LD A, (PL_HP)
    ADD A, 30
    CP 100
    JR C, .md_s
    LD A, 100
.md_s:
    LD (PL_HP), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 8
    LD (MSG_ID), A
    LD A, 5
    CALL MARK_HUD_BOTH
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_amo:
    CALL CHECK_NEAR_PLAYER_HALF
    OR A
    JP Z, .ut_n
    LD (IX+0), 0
    LD HL, PL_ITEMS
    INC (HL)
    LD A, (PL_AMMO)
    ADD A, 16
    CP 99
    JR C, .am_s
    LD A, 99
.am_s:
    LD (PL_AMMO), A
    LD A, 8
    LD (PICK_TMR), A
    LD A, 10
    LD (MSG_ID), A
    LD A, 5
    CALL MARK_HUD_BOTH
    LD A, 1
    CALL PLAY_SFX
    JP .ut_n

.ai_exp:
    DEC (IX+7)
    JP NZ, .ut_n
    LD (IX+0), 0
.ut_n:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .ut_l
    RET

CHECK_NEAR_PLAYER_HALF:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cn_xp
    CP $FF
    JR NZ, .cn_no
    LD A, L
    NEG
    JR .cn_xc
.cn_xp:
    LD A, L
.cn_xc:
    CP 160
    JR NC, .cn_no
    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR Z, .cn_yp
    CP $FF
    JR NZ, .cn_no
    LD A, L
    NEG
    JR .cn_yc
.cn_yp:
    LD A, L
.cn_yc:
    CP 160
    JR NC, .cn_no
    LD A, 1
    RET
.cn_no:
    XOR A
    RET

UPDATE_DOOMGUY_FACE:
    LD A, (PAIN_TMR)
    OR A
    JR NZ, .uf_pain
    LD A, (PL_HP)
    CP 35
    JR C, .uf_pain
    LD A, (GRIN_TMR)
    OR A
    JR NZ, .uf_grin
    LD A, (V_FRAME)
    AND 127
    CP 40
    JR C, .uf_c
    CP 72
    JR C, .uf_l
    CP 100
    JR C, .uf_c
    LD A, 2
    JR .uf_set
.uf_l:
    LD A, 1
    JR .uf_set
.uf_c:
    XOR A
    JR .uf_set
.uf_grin:
    LD A, 3
    JR .uf_set
.uf_pain:
    LD A, 4
.uf_set:
    LD (FACE_ID), A
    RET

; ============================================================================
; 3-BAND V9938 HARDWARE HMMV DEPTH-SHADED CEILING & FLOOR CLEAR!
; ============================================================================
CLEAR_VIEWPORT_3D:
    ; Cache start map cell & room floor type (0=Blue Carpet, 1=Toxic Nukage!)
    LD A, (PL_Y + 1)
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    LD HL, PL_X + 1
    OR (HL)
    LD (START_POS), A
    LD L, A
    LD H, PG_MAP
    LD A, (HL)
    AND 1
    LD (START_FLR), A

    LD HL, 0
    LD (CMD_DX), HL
    LD HL, 256
    LD (CMD_NX), HL

    ; Ceiling Band 1 (Y=12..33, 22px near overhead: Dark Steel $22 — ZERO vertical stripes!)
    LD A, 12
    LD (CMD_DY), A
    LD HL, 22
    LD (CMD_NY), HL
    LD A, $22
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Ceiling Band 2 (Y=34..55, 22px mid: Deep Gunmetal $11)
    LD A, 34
    LD (CMD_DY), A
    LD HL, 22
    LD (CMD_NY), HL
    LD A, $11
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Ceiling Band 3 (Y=56..75, 20px far horizon: Pure Shadow Black $00)
    LD A, 56
    LD (CMD_DY), A
    LD HL, 20
    LD (CMD_NY), HL
    XOR A
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Floor (Y=76..139, 64px): Clean Solid-Color 3-Band Perspective Depth Gradient!
    LD A, (START_FLR)
    OR A
    JR NZ, .fl_nuk

    ; DOOM FLAT14 Blue Carpet (Smooth Solid Ramp: Far $11 -> Mid $DD -> Near $EE!)
    LD A, 76
    LD (CMD_DY), A
    LD HL, 18
    LD (CMD_NY), HL
    LD A, $11
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    LD A, 94
    LD (CMD_DY), A
    LD HL, 22
    LD (CMD_NY), HL
    LD A, $DD
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    LD A, 116
    LD (CMD_DY), A
    LD HL, 24
    LD (CMD_NY), HL
    LD A, $EE
    LD (CMD_CLR), A
    JP EXEC_HMMV_BP

.fl_nuk:
    ; DOOM NUKAGE1 Glowing Toxic Green Pool (Smooth Solid Ramp: Far $11 -> Mid $BB -> Near $CC!)
    LD A, 76
    LD (CMD_DY), A
    LD HL, 18
    LD (CMD_NY), HL
    LD A, $11
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    LD A, 94
    LD (CMD_DY), A
    LD HL, 22
    LD (CMD_NY), HL
    LD A, $BB
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    LD A, 116
    LD (CMD_DY), A
    LD HL, 24
    LD (CMD_NY), HL
    LD A, $CC
    LD (CMD_CLR), A
    JP EXEC_HMMV_BP

; ============================================================================
; 64-COLUMN 8-BIT REGISTER-ONLY DDA + TRUE TEXTURED V9938 HMMM RENDERER!!
; ============================================================================
RENDER_DDA_MSX2:
    LD A, (PL_ANG)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (CUR_SIN), A
    LD H, PG_COS
    LD A, (HL)
    LD (CUR_COS), A

    XOR A
    LD (COL_X), A

.col_loop:
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, DATA_COL_ANG64
    ADD HL, DE
    LD A, (PL_ANG)
    ADD A, (HL)
    LD L, A
    LD H, PG_SIN
    LD A, (HL)
    LD (RAY_DX), A
    LD H, PG_COS
    LD A, (HL)
    LD (RAY_DY), A

    ; --- Setup 8-Bit X Axis ---
    LD A, (RAY_DX)
    OR A
    JR Z, .rx_zero
    BIT 7, A
    JR NZ, .rx_neg
    LD L, A
    LD A, 1
    LD (STEP_X), A
    LD A, (PL_X)
    CPL
    JR .rx_calc
.rx_neg:
    NEG
    LD L, A
    LD A, $FF
    LD (STEP_X), A
    LD A, (PL_X)
.rx_calc:
    LD E, A
    LD H, PG_DD8
    LD A, (HL)
    LD (DD_X), A
    CALL MUL_U8_U8_HL
    LD A, H
    LD (SIDE_X), A
    JR .ry_setup
.rx_zero:
    LD A, 255
    LD (SIDE_X), A
    LD (DD_X), A
    XOR A
    LD (STEP_X), A

.ry_setup:
    ; --- Setup 8-Bit Y Axis ---
    LD A, (RAY_DY)
    OR A
    JR Z, .ry_zero
    BIT 7, A
    JR NZ, .ry_neg
    LD L, A
    LD A, 16
    LD (STEP_Y), A
    LD A, (PL_Y)
    CPL
    JR .ry_calc
.ry_neg:
    NEG
    LD L, A
    LD A, $F0
    LD (STEP_Y), A
    LD A, (PL_Y)
.ry_calc:
    LD E, A
    LD H, PG_DD8
    LD A, (HL)
    LD (DD_Y), A
    CALL MUL_U8_U8_HL
    LD A, H
    LD (SIDE_Y), A
    JR .dda_start
.ry_zero:
    LD A, 255
    LD (SIDE_Y), A
    LD (DD_Y), A
    XOR A
    LD (STEP_Y), A

.dda_start:
    LD A, (SIDE_X)
    LD D, A
    LD A, (SIDE_Y)
    LD E, A
    LD A, (DD_X)
    LD B, A
    LD A, (DD_Y)
    LD C, A
    LD H, PG_MAP
    LD A, (START_POS)
    LD L, A

.dda_loop:
    LD A, D
    CP E
    JR NC, .dda_sy
    LD (HIT_DIST), A
    ADD A, B
    JR NC, .sx_ok
    LD A, 255
.sx_ok:
    LD D, A
    LD A, (STEP_X)
    ADD A, L
    LD L, A
    LD A, (HL)
    CP 4
    JR C, .dda_loop
    LD (HIT_CELL), A
    XOR A
    LD (HIT_SIDE), A
    JR .dda_tex

.dda_sy:
    LD A, E
    LD (HIT_DIST), A
    ADD A, C
    JR NC, .sy_ok
    LD A, 255
.sy_ok:
    LD E, A
    LD A, (STEP_Y)
    ADD A, L
    LD L, A
    LD A, (HL)
    CP 4
    JR C, .dda_loop
    LD (HIT_CELL), A
    LD A, 1
    LD (HIT_SIDE), A

.dda_tex:
    ; 1) Compute EXACT Horizontal Texture Coordinate tex_u (0..15) -> TEX_U_PX (0..60, step 4!)
    ;    X-wall: delta = (HIT_DIST * RAY_DY) >> 7; tex_u = ((PL_Y_FRAC>>4) + delta) & 15
    ;    Y-wall: delta = (HIT_DIST * RAY_DX) >> 7; tex_u = ((PL_X_FRAC>>4) + delta) & 15
    LD A, (HIT_SIDE)
    OR A
    JR NZ, .tu_y
    LD A, (RAY_DY)
    CALL CALC_TEX_DELTA     ; A = signed (HIT_DIST * A) >> 7
    LD B, A
    LD A, (PL_Y)
    JR .tu_fin
.tu_y:
    LD A, (RAY_DX)
    CALL CALC_TEX_DELTA
    LD B, A
    LD A, (PL_X)
.tu_fin:
    SRL A
    SRL A
    SRL A
    SRL A                   ; frac >> 4 (0..15)
    ADD A, B
    AND 15
    ADD A, A
    ADD A, A                ; 0, 4, 8, ..., 60!
    LD (TEX_U_PX), A

    ; 2) Remove fisheye: D_PERP = (HIT_DIST * cos_fix64[COL_X]) >> 8
    LD A, (COL_X)
    LD E, A
    LD D, 0
    LD HL, DATA_COS_FIX64
    ADD HL, DE
    LD E, (HL)
    LD A, (HIT_DIST)
    OR A
    JR NZ, .dp_m
    LD A, 1
.dp_m:
    CALL MUL_U8_U8_HL
    LD A, H
    OR A
    JR NZ, .dp_s
    LD A, 1
.dp_s:
    LD (D_PERP), A

    ; Store ZBUF[COL_X] = D_PERP!
    LD HL, ZBUF
    LD A, (COL_X)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (D_PERP)
    LD (HL), A

    ; Look up exact 1px wall half-height (2..64px -> 4..128px tall!)
    LD L, A
    LD H, PG_HALFH
    LD A, (HL)
    LD (HALF_H), A

    ; Prepare common DX = COL_X * 4, NX = 4, ARG = 0, OP = $D0 (HMMM!)
    LD A, (COL_X)
    ADD A, A
    ADD A, A
    LD (CMD_DX), A
    XOR A
    LD (CMD_DX + 1), A
    LD (CMD_ARG), A
    LD (CMD_SX + 1), A
    LD (CMD_NX + 1), A
    LD (CMD_NY + 1), A
    LD A, 4
    LD (CMD_NX), A
    LD A, (BACK_PAGE)
    LD (CMD_DY + 1), A
    LD A, $D0               ; HMMM!
    LD (CMD_OP), A

    ; Special Case: Outdoor Phobos Skybox Window (HIT_CELL == 9)!
    LD A, (HIT_CELL)
    CP 9
    JP Z, .draw_sky_win

    ; Pick 16-Color Texture Atlas Slot (base_sx in B, base_sy_lo in C, Page 2 hi=2!)
    CP 7
    JR Z, .tx_exit          ; Exit Reactor ALWAYS glows bright emerald!
    LD A, (D_PERP)
    CP 76
    JR NC, .tx_shad         ; Far fog shadow wall (> 4.75 cells)!
    LD A, (HIT_CELL)
    CP 4
    JR Z, .tx_stargr
    CP 5
    JR Z, .tx_startan
    CP 6
    JR Z, .tx_door
    ; Cell 8: Flickering Hell Crimson Red-Key Corridor!
    LD A, (FLICKER_ON)
    OR A
    JR NZ, .tx_shad
    LD B, 128               ; Tex 6 (128, 640)
    LD C, 128
    JR .tx_go
.tx_stargr:
    LD A, (HIT_SIDE)
    OR A
    LD B, 0                 ; Tex 0 (0, 512) Bright E/W
    LD C, 0
    JR Z, .tx_go
    LD B, 64                ; Tex 1 (64, 512) Shaded N/S!
    JR .tx_go
.tx_startan:
    LD A, (HIT_SIDE)
    OR A
    LD B, 128               ; Tex 2 (128, 512) Bright E/W
    LD C, 0
    JR Z, .tx_go
    LD B, 192               ; Tex 3 (192, 512) Shaded N/S!
    JR .tx_go
.tx_door:
    LD B, 0                 ; Tex 4 (0, 640) BIGDOOR Caution Airlock!
    LD C, 128
    JR .tx_go
.tx_exit:
    LD B, 64                ; Tex 5 (64, 640) Glowing Emerald Reactor Switch!
    LD C, 128
    JR .tx_go
.tx_shad:
    LD B, 192               ; Tex 7 (192, 640) Far Shadow Gunmetal!
    LD C, 128

.tx_go:
    ; SX = base_sx (B) + TEX_U_PX
    LD A, (TEX_U_PX)
    ADD A, B
    LD (CMD_SX), A
    ; SY = 512 + base_sy_lo (C) + 64 - HALF_H
    LD A, 64
    LD HL, HALF_H
    SUB (HL)
    ADD A, C
    LD (CMD_SY), A
    LD A, 2                 ; Page 2 ($10000 -> Y=512..767)!
    LD (CMD_SY + 1), A
    ; DY = 76 - HALF_H (horizon = 76!)
    LD A, 76
    SUB (HL)
    LD (CMD_DY), A
    ; NY = 2 * HALF_H (4..128px!)
    LD A, (HL)
    ADD A, A
    LD (CMD_NY), A
    CALL VDP_EXEC_CMD
    JR .col_next

.draw_sky_win:
    ; 1) Top Half (Y = 76 - HALF_H .. 75): TRUE NON-REPEATING 256x64 PANORAMIC PHOBOS SKYBOX (Page 3 Y=768..831)!
    ;    SX = ((PL_ANG + COL_X) & 63) * 4 -> smooth 360-deg scrolling mountain skyline & Martian moon!
    LD A, (COL_X)
    LD HL, PL_ANG
    ADD A, (HL)
    AND 63
    ADD A, A
    ADD A, A
    LD (CMD_SX), A
    LD A, 64
    LD HL, HALF_H
    SUB (HL)
    LD (CMD_SY), A
    LD A, 3                 ; Page 3 (Y=768..831)!
    LD (CMD_SY + 1), A
    LD A, 76
    SUB (HL)
    LD (CMD_DY), A
    LD A, (HL)
    LD (CMD_NY), A
    CALL VDP_EXEC_CMD

    ; 2) Bottom Half (Y = 76 .. 76 + HALF_H - 1): Waist-High STARTAN Tan Window Sill (Page 2 Tex 2!)
    LD A, (TEX_U_PX)
    ADD A, 128              ; Tex 2 STARTAN Bright
    LD (CMD_SX), A
    LD A, 64
    LD (CMD_SY), A
    LD A, 2                 ; Page 2!
    LD (CMD_SY + 1), A
    LD A, 76
    LD (CMD_DY), A
    LD A, (HALF_H)
    LD (CMD_NY), A
    CALL VDP_EXEC_CMD

.col_next:
    LD HL, COL_X
    INC (HL)
    LD A, (HL)
    CP 64
    JP NZ, .col_loop
    RET

; Signed (HIT_DIST_u8 * A_s8) >> 7 -> Signed 8-bit A (zero-loop Quarter-Square!)
CALC_TEX_DELTA:
    LD C, 0
    BIT 7, A
    JR Z, .ct_p
    NEG
    INC C
.ct_p:
    LD E, A
    LD A, (HIT_DIST)
    CALL MUL_U8_U8_HL
    ADD HL, HL              ; H = (HIT_DIST * |A|) >> 7!
    LD A, H
    BIT 0, C
    RET Z
    NEG
    RET

; ============================================================================
; TRUE 16-COLOR Z-BUFFERED LMMM (TIMP) 3D SPRITES + 48x48 WEAPONS + CROSSHAIR!
; ============================================================================
RENDER_SPRITES_MSX2:
    XOR A
    LD (AIM_LOCK), A

    ; 2 Depth-Ordered Passes: Pass 0 = Far (z >= 36, 16x16 LOD), Pass 1 = Close (z < 36, 32x32 LOD)!
    ; Automatically renders Far enemies BEHIND Close barrels/enemies with zero sort overhead!
    XOR A
    LD (SPR_PASS), A
    CALL RENDER_SPR_PASS
    LD A, 1
    LD (SPR_PASS), A
    CALL RENDER_SPR_PASS

    ; Draw 32x32 Blazing Muzzle Flash (Page 3 X=144, Y=880 -> DX=112, DY=68!)
    LD A, (FLASH_TMR)
    OR A
    JR Z, .rs_wp
    LD HL, 144
    LD (CMD_SX), HL
    LD HL, 768 + 112
    LD (CMD_SY), HL
    LD HL, 112
    LD (CMD_DX), HL
    LD A, 68
    LD (CMD_DY), A
    LD A, (BACK_PAGE)
    LD (CMD_DY + 1), A
    LD HL, 32
    LD (CMD_NX), HL
    LD (CMD_NY), HL
    XOR A
    LD (CMD_ARG), A
    LD A, $98               ; LMMM + TIMP (color 0 transparent!)
    LD (CMD_OP), A
    CALL VDP_EXEC_CMD

.rs_wp:
    ; Draw 48x48 Full-Color 16-Color 1st-Person Weapon (flush with Y=140 bottom bezel!)
    LD A, (WALK_BOB)
    AND 4
    SRL A
    LD B, A
    LD A, (RECOIL_TMR)
    OR A
    JR Z, .wp_y
    LD A, B
    ADD A, 6
    LD B, A
.wp_y:
    LD A, 92
    ADD A, B                ; DY = 92..100
    LD (CMD_DY), A
    LD C, A
    LD A, 140
    SUB C                   ; Clip NY = 140 - DY so weapon NEVER spills onto steel bezel!
    LD (CMD_NY), A
    XOR A
    LD (CMD_NY + 1), A
    LD A, (BACK_PAGE)
    LD (CMD_DY + 1), A

    ; SX = PL_WEAP * 48 (0=Pistol, 48=Pump Shotgun, 96=Chaingun!)
    LD A, (PL_WEAP)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; *16
    LD B, A
    ADD A, A                ; *32
    ADD A, B                ; *48!
    LD L, A
    LD H, 0
    LD (CMD_SX), HL
    LD HL, 768 + 104        ; Page 3 Y=104!
    LD (CMD_SY), HL
    LD HL, 104              ; Centered X = (256 - 48) / 2 = 104!
    LD (CMD_DX), HL
    LD HL, 48
    LD (CMD_NX), HL
    XOR A
    LD (CMD_ARG), A
    LD A, $98               ; LMMM + TIMP!
    LD (CMD_OP), A
    CALL VDP_EXEC_CMD

    ; Draw Crisp 1px Center Crosshair at (128, 76) via 2 tiny HMMVs (Cyan-White $FF normal, Hell Red $99 on Lock!)
    LD A, (AIM_LOCK)
    OR A
    LD A, $FF
    JR Z, .xh_c
    LD A, $99               ; BRIGHT HELL RED TARGET LOCK!!
.xh_c:
    LD (CMD_CLR), A
    ; Horizontal bar: X=124..131 (8px), Y=76 (1px)
    LD HL, 124
    LD (CMD_DX), HL
    LD A, 76
    LD (CMD_DY), A
    LD HL, 8
    LD (CMD_NX), HL
    LD HL, 1
    LD (CMD_NY), HL
    CALL EXEC_HMMV_BP
    ; Vertical bar: X=128..129 (2px), Y=72..79 (8px)
    LD HL, 128
    LD (CMD_DX), HL
    LD A, 72
    LD (CMD_DY), A
    LD HL, 2
    LD (CMD_NX), HL
    LD HL, 8
    LD (CMD_NY), HL
    JP EXEC_HMMV_BP

RENDER_SPR_PASS:
    LD IX, THING_TBL
    LD B, 10
.sp_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .sp_n

    ; Fast bounding-box cull (skip >= 7 cells away)
    LD A, (PL_X + 1)
    SUB (IX+2)
    JR NC, .bbx
    NEG
.bbx:
    CP 7
    JP NC, .sp_n
    LD A, (PL_Y + 1)
    SUB (IX+4)
    JR NC, .bby
    NEG
.bby:
    CP 7
    JP NC, .sp_n

    CALL TRANSFORM_IX_TO_UZ ; HL=u (1/32 cell), DE=z (1/16 cell)
    BIT 7, D
    JP NZ, .sp_n
    LD A, D
    OR A
    JP NZ, .sp_n
    LD A, E
    CP 5
    JP C, .sp_n
    LD (SPR_Z), A

    ; Depth pass filter: Pass 0 = Far (z >= 36, 16x16), Pass 1 = Close (z < 36, 32x32)!
    LD A, (SPR_PASS)
    OR A
    LD A, (SPR_Z)
    JR NZ, .ps_close
    CP 36
    JP C, .sp_n
    LD A, 16
    LD (SPR_SZ), A
    JR .sp_proj
.ps_close:
    CP 36
    JP NC, .sp_n
    LD A, 32
    LD (SPR_SZ), A

.sp_proj:
    ; Project 1px screen X: px = 128 + 1.5 * ((u * spr_recip[z]) >> 4)
    LD A, (SPR_Z)
    LD L, A
    LD H, PG_SPR_RECIP
    LD A, (HL)
    LD HL, (TMP_2)
    CALL PROJ_U_TO_PX256
    LD A, H
    OR A
    JP NZ, .sp_n
    LD A, L
    LD (SPR_SX), A

    ; Exact 64-column Z-buffer check: ZBUF[px >> 2] + 3 >= SPR_Z!
    SRL A
    SRL A                   ; col = 0..63
    LD E, A
    LD D, 0
    LD HL, ZBUF
    ADD HL, DE
    LD A, (HL)
    ADD A, 3
    JR NC, .zb_ok
    LD A, 255
.zb_ok:
    LD HL, SPR_Z
    CP (HL)
    JP C, .sp_n             ; Behind wall!

    ; Check Target-Lock Crosshair (Barrel or Imp centered in X = 110..146!)
    LD A, (IX+0)
    CP 1
    JR Z, .chk_lk
    CP 2
    JR NZ, .no_lk
.chk_lk:
    LD A, (SPR_SX)
    CP 110
    JR C, .no_lk
    CP 146
    JR NC, .no_lk
    LD A, 1
    LD (AIM_LOCK), A
.no_lk:

    ; Compute sprite top-left X = clamp(SPR_SX - SPR_SZ/2, 0..256-SPR_SZ)
    LD A, (SPR_SZ)
    SRL A
    LD C, A
    LD A, (SPR_SX)
    SUB C
    JR NC, .sx1
    XOR A
.sx1:
    LD B, A
    LD A, 255
    LD HL, SPR_SZ
    SUB (HL)
    CP B
    JR NC, .sx2
    LD B, A
.sx2:
    LD A, B
    LD (SPR_SX), A

    ; Compute floor-resting 1px Y: floor = 76 + half_h[z], top = floor - SPR_SZ (Fireball/Explosion float!)
    LD A, (SPR_Z)
    LD L, A
    LD H, PG_HALFH
    LD A, (HL)
    ADD A, 76
    LD HL, SPR_SZ
    SUB (HL)
    LD C, A
    LD A, (IX+0)
    CP 3                    ; Fireball floats at horizon!
    JR Z, .sy_mid
    CP 7                    ; Explosion floats!
    JR Z, .sy_mid
    LD A, C
    JR .sy_cl
.sy_mid:
    LD A, (SPR_SZ)
    SRL A
    LD B, A
    LD A, 76
    SUB B
.sy_cl:
    CP 12
    JR NC, .sy1
    LD A, 12
.sy1:
    LD B, A
    LD A, 140
    LD HL, SPR_SZ
    SUB (HL)
    CP B
    JR NC, .sy2
    LD B, A
.sy2:
    LD A, B
    LD (SPR_SY), A

    ; Pick Sprite Slot Index (0..7) on Page 3:
    ;   0=Imp, 1=ImpCharge, 2=Barrel, 3=Explosion, 4=Medkit, 5=Ammo, 6=RedKey, 7=Fireball!
    LD A, (IX+0)
    CP 1
    JR Z, .id_bar
    CP 2
    JR Z, .id_imp
    CP 3
    JR Z, .id_fb
    CP 4
    JR Z, .id_key
    CP 5
    JR Z, .id_med
    CP 6
    JR Z, .id_amo
    LD A, 3                 ; Explosion FX!
    JR .id_go
.id_bar:
    LD A, 2
    JR .id_go
.id_imp:
    LD A, (IX+7)
    CP 40
    LD A, 0
    JR C, .id_go
    LD A, 1                 ; Imp Telegraph Charge Pose!
    JR .id_go
.id_fb:
    LD A, 7
    JR .id_go
.id_key:
    LD A, 6
    JR .id_go
.id_med:
    LD A, 4
    JR .id_go
.id_amo:
    LD A, 5

.id_go:
    ; Close (32x32): SX = id*32, SY = 768+152; Far (16x16): SX = id*16, SY = 768+184!
    LD B, A
    LD A, (SPR_SZ)
    CP 32
    JR Z, .sz_32
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; id * 16
    LD (CMD_SX), A
    LD A, 184
    LD (CMD_SY), A
    JR .sp_blit
.sz_32:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; id * 32
    LD (CMD_SX), A
    LD A, 152
    LD (CMD_SY), A

.sp_blit:
    XOR A
    LD (CMD_SX + 1), A
    LD (CMD_DX + 1), A
    LD (CMD_NX + 1), A
    LD (CMD_NY + 1), A
    LD (CMD_ARG), A
    LD A, 3                 ; Page 3!
    LD (CMD_SY + 1), A
    LD A, (SPR_SX)
    LD (CMD_DX), A
    LD A, (SPR_SY)
    LD (CMD_DY), A
    LD A, (BACK_PAGE)
    LD (CMD_DY + 1), A
    LD A, (SPR_SZ)
    LD (CMD_NX), A
    LD (CMD_NY), A
    LD A, $98               ; LMMM + TIMP (color 0 transparent!)
    LD (CMD_OP), A
    CALL VDP_EXEC_CMD

.sp_n:
    POP BC
    LD DE, 12
    ADD IX, DE
    DEC B
    JP NZ, .sp_l
    RET

; ============================================================================
; [M] 16-COLOR 16x16 E1M1 MINIMAP VIA V9938 HMMV!
; ============================================================================
RENDER_MINIMAP_MSX2:
    ; Clear viewport to pure black ($00)
    LD HL, 0
    LD (CMD_DX), HL
    LD HL, 256
    LD (CMD_NX), HL
    LD A, 12
    LD (CMD_DY), A
    LD HL, 128
    LD (CMD_NY), HL
    XOR A
    LD (CMD_CLR), A
    CALL EXEC_HMMV_BP

    ; Draw 16x16 grid (8x8px per cell = 128x128px centered at X=64..191, Y=12..139!)
    LD HL, 8
    LD (CMD_NX), HL
    LD (CMD_NY), HL
    LD C, 15                ; map y = 15 down to 0 (North-up!)
    LD B, 12                ; screen DY = 12..132
    LD A, 12
    LD (CMD_DY), A
.mm_y:
    PUSH BC
    LD A, C
    RLCA
    RLCA
    RLCA
    RLCA
    AND $F0
    LD E, A
    LD D, PG_MAP
    LD A, 64                ; screen DX = 64..184
    LD (TMP_0), A
    LD B, 16
.mm_x:
    PUSH BC
    PUSH DE
    LD A, (DE)
    CP 0
    JR Z, .mc_blu
    CP 1
    JR Z, .mc_nuk
    CP 6
    JR Z, .mc_dr
    CP 7
    JR Z, .mc_ex
    CP 8
    JR Z, .mc_rd
    CP 9
    JR Z, .mc_sky
    LD A, $33               ; Steel wall
    JR .mc_go
.mc_blu:
    LD A, $DD               ; Blue Carpet
    JR .mc_go
.mc_nuk:
    LD A, $BB               ; Nukage Green
    JR .mc_go
.mc_dr:
    LD A, $AA               ; Amber Airlock Door
    JR .mc_go
.mc_ex:
    LD A, $CC               ; Glowing Exit Switch
    JR .mc_go
.mc_rd:
    LD A, $88               ; Red-Key Corridor Wall
    JR .mc_go
.mc_sky:
    LD A, $EE               ; Phobos Sky Window
.mc_go:
    LD (CMD_CLR), A
    LD A, (TMP_0)
    LD (CMD_DX), A
    XOR A
    LD (CMD_DX + 1), A
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    CALL EXEC_HMMV_BP
    LD A, (TMP_0)
    ADD A, 8
    LD (TMP_0), A
    POP DE
    POP BC
    INC DE
    DJNZ .mm_x
    POP BC
    LD A, B
    ADD A, 8
    LD B, A
    LD (CMD_DY), A
    DEC C
    LD A, C
    CP 255
    JR NZ, .mm_y_set
    JR .mm_pl
.mm_y_set:
    LD A, B
    LD (CMD_DY), A
    JP .mm_y

.mm_pl:
    ; Stamp Bright White 4x4 Player Dot at (64 + PL_X*8 + 2, 12 + (15 - PL_Y)*8 + 2)!
    LD A, (PL_X + 1)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 66
    LD (CMD_DX), A
    XOR A
    LD (CMD_DX + 1), A
    LD A, (PL_Y + 1)
    LD B, A
    LD A, 15
    SUB B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 14
    LD (CMD_DY), A
    LD HL, 4
    LD (CMD_NX), HL
    LD (CMD_NY), HL
    LD A, $FF
    LD (CMD_CLR), A
    JP EXEC_HMMV_BP

; ============================================================================
; DUAL-PAGE STBAR HUD UPDATER (UPDATES ONLY HIDDEN BACK_PAGE -> ZERO FLICKER!)
; ============================================================================
UPDATE_STBAR_HUD_BP:
    LD A, (BACK_PAGE)
    LD (TXT_PAGE), A
    OR A
    JR NZ, .us_p1
    LD IX, FACE_P0
    LD IY, HUD_DIRTY_P0
    JR .us_chk
.us_p1:
    LD IX, FACE_P1
    LD IY, HUD_DIRTY_P1
.us_chk:
    ; 1) Update 16-Color DOOMGUY Portrait on BACK_PAGE if changed!
    LD A, (FACE_ID)
    CP (IX+0)
    JR Z, .us_txt
    LD (IX+0), A
    CALL STAMP_DOOMGUY_BP

.us_txt:
    LD A, (IY+0)
    OR A
    RET Z
    BIT 0, A
    JR NZ, .uh_left
    BIT 1, A
    JP NZ, .uh_right
    BIT 2, A
    JP NZ, .uh_msg
    RET

.uh_left:
    LD A, (IY+0)
    AND $FE
    LD (IY+0), A
    LD A, 1
    LD (TXT_BG), A

    ; AMMO (Bright Red 9)
    LD HL, TPL_AMMO
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_AMMO)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT2_TO_DE
    LD A, 8
    LD (TXT_X), A
    LD A, 155
    LD (TXT_Y), A
    LD A, 9
    LD (TXT_FG), A
    LD HL, LINE_STR
    CALL DRAW_STR4_S5

    ; HEALTH (Glowing Green 12)
    LD HL, TPL_HP
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 8
    CALL FMT3_TO_DE
    LD A, 8
    LD (TXT_X), A
    LD A, 165
    LD (TXT_Y), A
    LD A, 12
    LD (TXT_FG), A
    LD HL, LINE_STR
    CALL DRAW_STR4_S5

    ; ARMS (Gold 10)
    LD A, 8
    LD (TXT_X), A
    LD A, 175
    LD (TXT_Y), A
    LD A, 10
    LD (TXT_FG), A
    LD HL, TPL_ARMS
    CALL DRAW_STR4_S5

    ; WEAPON (Bright Silver 4)
    LD A, 8
    LD (TXT_X), A
    LD A, 185
    LD (TXT_Y), A
    LD A, 4
    LD (TXT_FG), A
    LD A, (PL_WEAP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, WEAP_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    JP DRAW_STR4_S5

.uh_right:
    LD A, (IY+0)
    AND $FD
    LD (IY+0), A
    LD A, 1
    LD (TXT_BG), A

    ; ITEMS (Cyan-White 15)
    LD HL, TPL_ITEMS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_ITEMS)
    ADD A, '0'
    LD (LINE_STR + 8), A
    LD A, 152
    LD (TXT_X), A
    LD A, 155
    LD (TXT_Y), A
    LD A, 15
    LD (TXT_FG), A
    LD HL, LINE_STR
    CALL DRAW_STR4_S5

    ; KILLS (Bright Silver 4)
    LD HL, TPL_KILLS
    LD DE, LINE_STR
    LD BC, 25
    LDIR
    LD A, (PL_KILLS)
    ADD A, '0'
    LD (LINE_STR + 8), A
    LD A, 152
    LD (TXT_X), A
    LD A, 165
    LD (TXT_Y), A
    LD A, 4
    LD (TXT_FG), A
    LD HL, LINE_STR
    CALL DRAW_STR4_S5

    ; KEYCARD (Bright Hell Red 9)
    LD A, 152
    LD (TXT_X), A
    LD A, 175
    LD (TXT_Y), A
    LD A, 9
    LD (TXT_FG), A
    LD A, (PL_KEYS)
    OR A
    LD HL, STR_KEY_NO
    JR Z, .kw
    LD HL, STR_KEY_RD
.kw:
    CALL DRAW_STR4_S5

    ; SECTOR NAME (Warm Tan 7)
    LD A, 152
    LD (TXT_X), A
    LD A, 185
    LD (TXT_Y), A
    LD A, 7
    LD (TXT_FG), A
    LD A, (PL_SEC)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SEC_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    JP DRAW_STR4_S5

.uh_msg:
    LD A, (IY+0)
    AND $FB
    LD (IY+0), A
    LD A, 8
    LD (TXT_X), A
    LD A, 195
    LD (TXT_Y), A
    LD A, 10                ; Blazing Amber Message!
    LD (TXT_FG), A
    LD A, 1
    LD (TXT_BG), A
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
    JP DRAW_STR4_S5

; ============================================================================
; ZERO-LOOP 512-ENTRY QUARTER-SQUARE MATH ENGINE
; ============================================================================
MUL_U8_U8_HL:
    LD B, A
    ADD A, E
    LD L, A
    LD A, PG_SQ_LO
    ADC A, 0
    LD H, A
    LD D, (HL)
    INC H
    INC H
    LD H, (HL)
    LD L, D
    PUSH HL
    LD A, B
    SUB E
    JR NC, .mu_d
    NEG
.mu_d:
    LD L, A
    LD H, PG_SQ_LO
    LD E, (HL)
    LD H, PG_SQ_HI
    LD D, (HL)
    POP HL
    OR A
    SBC HL, DE
    RET

MUL_S8_S8_HL:
    LD C, 0
    BIT 7, A
    JR Z, .m1
    NEG
    INC C
.m1:
    LD E, A
    LD A, B
    BIT 7, A
    JR Z, .m2
    NEG
    INC C
.m2:
    CALL MUL_U8_U8_HL
    BIT 0, C
    RET Z
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
    RET

PROJ_U_TO_PX256:
    LD C, 0
    BIT 7, H
    JR Z, .pp_p
    INC C
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.pp_p:
    LD E, A
    LD A, H
    OR A
    LD A, L
    JR Z, .pp_m
    LD A, 255
.pp_m:
    CALL MUL_U8_U8_HL
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD D, H
    LD E, L
    SRL D
    RR E
    ADD HL, DE
    BIT 0, C
    JR Z, .pp_a
    EX DE, HL
    LD HL, 0
    OR A
    SBC HL, DE
.pp_a:
    LD DE, 128
    ADD HL, DE
    RET

TRANSFORM_IX_TO_UZ:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD A, L
    LD (TMP_0), A

    LD L, (IX+3)
    LD H, (IX+4)
    LD DE, (PL_Y)
    OR A
    SBC HL, DE
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    LD A, L
    LD (TMP_1), A

    LD A, (TMP_0)
    LD B, A
    LD A, (CUR_COS)
    CALL MUL_S8_S8_HL
    PUSH HL
    LD A, (TMP_1)
    LD B, A
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_HL
    POP DE
    EX DE, HL
    OR A
    SBC HL, DE
    CALL ASR_HL_6
    LD (TMP_2), HL

    LD A, (TMP_0)
    LD B, A
    LD A, (CUR_SIN)
    CALL MUL_S8_S8_HL
    PUSH HL
    LD A, (TMP_1)
    LD B, A
    LD A, (CUR_COS)
    CALL MUL_S8_S8_HL
    POP DE
    ADD HL, DE
    ADD HL, HL
    LD E, H
    SBC A, A
    LD D, A
    LD HL, (TMP_2)
    RET

ASR_HL_6:
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    SRA H
    RR L
    RET

SIGN_EXT_DE:
    LD E, A
    LD D, 0
    BIT 7, E
    RET Z
    LD D, $FF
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

; ============================================================================
; INPUTS & E1M1 DRIVING METAL PSG RIFF
; ============================================================================
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 10
    LD (HL), 0
    LDIR

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_FIRE), A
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
     JR NZ, .r2k
     LD A, 1
     LD (K_R), A

.r2k:
    LD A, 2
    CALL SNSMAT
    BIT 6, A
    JR NZ, .r3k
    LD A, 1
    LD (K_SL), A
.r3k:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r3d
    LD A, 1
    LD (K_WEAP), A
.r3d:
    BIT 1, B
    JR NZ, .r3e
    LD A, 1
    LD (K_SR), A
.r3e:
    BIT 2, B
    JR NZ, .r4k
    LD A, 1
    LD (K_SR), A
.r4k:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .r4q
    LD A, 1
    LD (K_MAP), A
.r4q:
    BIT 6, B
    JR NZ, .r4r
    LD A, 1
    LD (K_SL), A
.r4r:
    BIT 7, B
    JR NZ, .r5k
    LD A, 1
    LD (K_RST), A
.r5k:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 5, B
    JR NZ, .r5z
    LD A, 1
    LD (K_USE), A
.r5z:
    BIT 7, B
    RET NZ
    LD A, 1
    LD (K_FIRE), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 10
    JR Z, .ps_t
    LD A, 6
.ps_t:
    LD (SFX_TMR), A
    RET

AUDIO_UPDATE:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .au_sfx

    LD A, (MUS_STEP)
    INC A
    AND 15
    LD (MUS_STEP), A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, E1M1_RIFF_A
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    INC HL
    LD E, (HL)
    LD A, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT

    LD A, (MUS_STEP)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, E1M1_RIFF_B
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    INC HL
    LD E, (HL)
    LD A, 3
    CALL PSG_OUT
    LD A, 9
    LD E, 7
    CALL PSG_OUT

.au_sfx:
    LD A, (SFX_TMR)
    OR A
    JR Z, .sfx_off
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .s_pick
    LD A, 7
    LD E, $9C
    CALL PSG_OUT
    LD A, (SFX_TYPE)
    CP 3
    LD E, 26
    JR Z, .s_np
    CP 4
    LD E, 22
    JR Z, .s_np
    LD E, 14
.s_np:
    LD A, 6
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s_pick:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $40
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.sfx_off:
    LD A, 7
    LD E, $BC
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

E1M1_RIFF_A:
    DW 1357, 1357, 678, 1357, 1357, 761, 1357, 1357
    DW 854,  1357, 960, 1357, 1357, 906, 854,  1357
E1M1_RIFF_B:
    DW 906,  906,  453, 906,  906,  508, 906,  906
    DW 570,  906,  640, 906,  906,  604, 570,  906

; 10 World Things in 8.8 Fixed-Point Cell Coordinates (12B each):
INIT_THINGS:
    DB 1
    DW $074D, $0433
    DB 0, 2, 0, 0, 0, 0, 0
    DB 6
    DW $06A6, $0326
    DB 0, 1, 0, 0, 0, 0, 0
    DB 1
    DW $0680, $0B00
    DB 0, 2, 0, 0, 0, 0, 0
    DB 2
    DW $0800, $0B80
    DB 0, 5, 10, 0, 0, 0, 0
    DB 2
    DW $0380, $0A80
    DB 0, 5, 20, 0, 0, 0, 0
    DB 5
    DW $0280, $0A80
    DB 0, 1, 0, 0, 0, 0, 0
    DB 4
    DW $0180, $0A80
    DB 0, 1, 0, 0, 0, 0, 0
    DB 2
    DW $0D80, $0A80
    DB 0, 6, 16, 0, 0, 0, 0
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0
    DB 0
    DW 0, 0
    DB 0, 0, 0, 0, 0, 0, 0

STR_TOP_HDR: DB "MSX2-DOOM: E1M1 HANGAR 86  [SCREEN 5 V9938 64-COL]", 0
TPL_AMMO:    DB "AMMO  : 36              ", 0
TPL_HP:      DB "HEALTH: 100%            ", 0
TPL_ARMS:    DB "ARMS  : [1] [2] [3]     ", 0
TPL_ITEMS:   DB "ITEMS : 0/3             ", 0
TPL_KILLS:   DB "KILLS : 0/3             ", 0
STR_KEY_NO:  DB "KEY   : [NEED RED KEY]  ", 0
STR_KEY_RD:  DB "KEY   : [RED KEYCARD!]  ", 0
STR_CTRL:    DB "ARROWS:MOVE [A/D]:STRAFE [Z]:FIRE [X]:USE [C]:WEAP [M]:MAP  ", 0

WEAP_PTRS:   DW WP_0, WP_1, WP_2
WP_0:        DB "WEAP  : PISTOL          ", 0
WP_1:        DB "WEAP  : PUMP SHOTGUN    ", 0
WP_2:        DB "WEAP  : CHAINGUN        ", 0

SEC_NAMES:   DW SN_0, SN_1, SN_2, SN_3, SN_4, SN_5
SN_0:        DB "S0:HANGAR  (MSX2 SC5)   ", 0
SN_1:        DB "S1:PASSAGE (MSX2 SC5)   ", 0
SN_2:        DB "S2:NUKAGE  (MSX2 SC5)   ", 0
SN_3:        DB "S3:FLICKER (RED KEY!)   ", 0
SN_4:        DB "S4:AIRLOCK (STEEL DOOR) ", 0
SN_5:        DB "S5:EXIT    (REACTOR!)   ", 0

MSG_PTRS:    DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7, M_8, M_9, M_10
M_0:         DB "MSX2-DOOM SC5: 64-COL TEXTURED + V9938 BLITTER! GET RED KEY!", 0
M_1:         DB "HEAD NORTH INTO NUKAGE HALL & WEST RED-KEY CORRIDOR!        ", 0
M_2:         DB "RED KEYCARD ACCEPTED!! AIRLOCK DOOR OPENED!!                ", 0
M_3:         DB "CYBER-IMP FRAGGED!! DOOMGUY GRINS WITH SATISFACTION!!       ", 0
M_4:         DB "NUKAGE BARREL DETONATED!! MASSIVE SPLASH BLAST!!            ", 0
M_5:         DB "E1M1 HANGAR 86 CLEARED!! MSX2 SCREEN 5 COMPLETE! [R]:REPLAY ", 0
M_6:         DB "RED KEYCARD ACQUIRED!! HEAD EAST TO UNLOCK AIRLOCK DOOR!    ", 0
M_7:         DB "ACCESS DENIED!! FIND RED KEYCARD IN WEST FLICKER CORRIDOR!  ", 0
M_8:         DB "MEDKIT ACQUIRED!! +30 HEALTH RESTORED!                      ", 0
M_9:         DB "DOOMGUY FALLEN!! PRESS [R] TO RESTART E1M1 HANGAR 86!       ", 0
M_10:        DB "SHOTGUN SHELL BOX ACQUIRED!! +16 AMMO LOADED!               ", 0

""" + COMMON_TAIL + r"""
; Page 1 Compressed Sprite/Skybox/DOOMGUY Atlas (fits comfortably below $7FFF!)
DATA_PAGE3_RLE:
    INCBIN "build/doom_msx2_assets/page3_rle.bin"

; ============================================================================
; PAGE 2 ($8000..$BFFF): PAGE-ALIGNED MATH LUTS + WALL TEXTURE ATLAS RLE!
; ============================================================================
    ORG $8000
DATA_SIN:
    INCBIN "build/doom_msx2_assets/sin256.bin"
    ORG $8100
DATA_COS:
    INCBIN "build/doom_msx2_assets/cos256.bin"
    ORG $8200
DATA_DD8:
    INCBIN "build/doom_msx2_assets/dd_8bit128.bin"
    ORG $8400
DATA_SQ_LO:
    INCBIN "build/doom_msx2_assets/sq_lo512.bin"
    ORG $8600
DATA_SQ_HI:
    INCBIN "build/doom_msx2_assets/sq_hi512.bin"
    ORG $8800
DATA_HALFH:
    INCBIN "build/doom_msx2_assets/half_h256.bin"
    ORG $8900
DATA_SPR_RECIP:
    INCBIN "build/doom_msx2_assets/spr_recip256.bin"
    ORG $8A00
DATA_COL_ANG64:
    INCBIN "build/doom_msx2_assets/col_ang64.bin"
DATA_COS_FIX64:
    INCBIN "build/doom_msx2_assets/cos_fix64.bin"
DATA_PAL32:
    INCBIN "build/doom_msx2_assets/palette32.bin"
DATA_MAP256:
    INCBIN "build/doom_msx2_assets/e1m1_map256.bin"
DATA_FONT4:
    INCBIN "build/doom_msx2_assets/font4x8.bin"
DATA_PAGE2_RLE:
    INCBIN "build/doom_msx2_assets/page2_rle.bin"
"""


def build_doom_msx2():
    src = make_doom_msx2_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_doom_msx2.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_doom_msx2.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_doom_msx2.rom (MSX2 SCREEN 5 DOOM!!): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")
    print(f"  Page1 end=${0x4000+c_end:04X}, Page2 end=${0x8000+d_end:04X}")
    print(f"  RENDER_DDA_MSX2=${syms['RENDER_DDA_MSX2']:04X}, RENDER_SPRITES_MSX2=${syms['RENDER_SPRITES_MSX2']:04X}, "
          f"FLIP_MSX2_PAGE=${syms['FLIP_MSX2_PAGE']:04X}")


if __name__ == "__main__":
    build_doom_msx2()
