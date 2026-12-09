; ============================================================================
; RUNUP (Working Title) - MSX1 32KB Flat ROM (TMS9918A SCREEN 2 / PSG)
; 60 FPS 4-Phase (2px-step) Smooth Vertical Scroll + Up to 480 px/s (LV 8)
; Split-screen vertical auto-runner with bidirectional input lag & NORMAL/MIRROR
; C-BIOS compatible, English-only UI
; ============================================================================

        ORG 0x4000

; --- MSX ROM Header ---
        DB "AB"
        DW MAIN_ENTRY
        DW 0x0000
        DW 0x0000
        DW 0x0000
        DS 6, 0

; --- MSX1 BIOS Entry Points ---
WRTVDP  EQU 0x0047
WRTVRM  EQU 0x004D
FILVRM  EQU 0x0056
LDIRVM  EQU 0x005C
CHGMOD  EQU 0x005F
GICINI  EQU 0x0090
WRTPSG  EQU 0x0093
GTSTCK  EQU 0x00D5
GTTRIG  EQU 0x00D8
SNSMAT  EQU 0x0141
JIFFY   EQU 0xFC9E

; --- VRAM Addresses (SCREEN 2) ---
VRAM_PGT0 EQU 0x0000
VRAM_PGT1 EQU 0x0800
VRAM_PGT2 EQU 0x1000
VRAM_PNT  EQU 0x1800
VRAM_SAT  EQU 0x1B00
VRAM_CT0  EQU 0x2000
VRAM_CT1  EQU 0x2800
VRAM_CT2  EQU 0x3000
VRAM_SPT  EQU 0x3800

; --- Tile IDs (Aligned with 4-phase gfx_data.py) ---
T_SPACE   EQU 0x20
T_G_EMP   EQU 0x78
T_G_CYN   EQU 0x79
T_G_YEL   EQU 0x7A
T_G_RED   EQU 0x7B
T_G_GRN   EQU 0x7C
T_G_MID   EQU 0x7D
T_ROAD    EQU 0x80
T_LANE0   EQU 0x84  ; 0x84..0x87 (4 phases)
T_BORD0   EQU 0x88  ; 0x88..0x8B (4 phases)
; Pre-shifted object/item blocks: base = 0x88 + cell_type*8 (cell_type 1..7)
;   +0..3 = TOP tile for phase 0..3
;   +4..7 = BOT overflow tile for phase 0..3

; --- Cell Types in Grid ---
C_EMPTY   EQU 0
C_LOWBAR  EQU 1
C_PILLAR  EQU 2
C_PIT     EQU 3
C_ISYNC   EQU 4
C_ILAGP   EQU 5
C_ILAGM   EQU 6
C_IMED    EQU 7

; --- Runner Struct Offsets (8 bytes) ---
R_X       EQU 0
R_JUMP    EQU 1
R_DASH    EQU 2
R_DDIR    EQU 3
R_DCD     EQU 4
R_INV     EQU 5
R_HP      EQU 6
R_SIDE    EQU 7     ; 0=MAIN, 1=ECHO

; --- RAM Layout (0xC000 - 0xC6FF) ---
GAME_STATE    EQU 0xC000  ; 0=TITLE, 1=PLAY, 2=PAUSE, 3=GAMEOVER
GAME_MODE     EQU 0xC001  ; 0=NORMAL, 1=MIRROR
START_LV      EQU 0xC002  ; 1..8 (Title screen selectable!)
FRAME_CNT     EQU 0xC003
SCROLL_SUB    EQU 0xC004  ; 0..31 quarter-pixel accumulator (8=2px, 32=8px row)
SCROLL_PHASE  EQU 0xC005  ; 0..3 (0, 2, 4, 6 px)
WAVE_CD       EQU 0xC006
SPD_LV        EQU 0xC007  ; 1..8
SPD_FLASH     EQU 0xC008
MUTE_FLAG     EQU 0xC009
FALL_SIDE     EQU 0xC00A  ; 0=MAIN, 1=ECHO
PREV_RAW      EQU 0xC00B
DT_L_TMR      EQU 0xC00C
DT_R_TMR      EQU 0xC00D
PREV_KEYS     EQU 0xC00E  ; bit0=P, bit1=M
RNG_SEED      EQU 0xC010  ; 2 bytes (0xC010..0xC011)
DIST_LO       EQU 0xC012
DIST_HI       EQU 0xC013
HI_LO         EQU 0xC014
HI_HI         EQU 0xC015
NEXT_SPD_LO   EQU 0xC016
NEXT_SPD_HI   EQU 0xC017

; Lag variables
RING_HEAD     EQU 0xC018
ITEM_LAG_PTS  EQU 0xC019  ; signed -10..+10
TARGET_LAG_PT EQU 0xC01A  ; signed -10..+10
CUR_LAG_FR    EQU 0xC01B  ; signed -30..+30
LAG_CONV_CNT  EQU 0xC01C
MAIN_ACT      EQU 0xC01D
ECHO_ACT      EQU 0xC01E
TRACK_DIRTY   EQU 0xC01F
HUD_DIRTY     EQU 0xC020
NEED_FLUSH    EQU 0xC021  ; 1=flush SCR_BUF at next VBlank
NEED_SPR      EQU 0xC022  ; 1=flush SAT_BUF at next VBlank

; Audio variables
SFX_ID        EQU 0xC024
SFX_TMR       EQU 0xC025
BGM_STEP      EQU 0xC026
BGM_TMR       EQU 0xC027

; Runner structs (8 bytes each)
MAIN_RUN      EQU 0xC030
ECHO_RUN      EQU 0xC038

; Temporary scratch
TMP_ROW       EQU 0xC040  ; 4 bytes for spawned row
TMP_A         EQU 0xC044
TMP_B         EQU 0xC045
CUR_ROW_IDX   EQU 0xC046
NUM_BUF       EQU 0xC048  ; 6 bytes ASCII digits

; 64-byte Input Ring Buffer (aligned to 0xC100)
INPUT_RING    EQU 0xC100

; Track Grids (24 rows * 4 lanes = 96 bytes each)
LEFT_GRID     EQU 0xC180  ; 96 bytes (0xC180..0xC1DF)
RIGHT_GRID    EQU 0xC1E0  ; 96 bytes (0xC1E0..0xC23F)

; Sprite Attribute Buffer (20 bytes)
SAT_BUF       EQU 0xC240

; Screen Name Table Shadow Buffer (768 bytes: 0xC300..0xC5FF)
SCR_BUF       EQU 0xC300

; ============================================================================
; MAIN ENTRY & INITIALIZATION
; ============================================================================
MAIN_ENTRY:
        DI
        LD SP, 0xF000
        EI

        ; Switch to SCREEN 2
        LD A, 2
        CALL CHGMOD

        ; Set 16x16 sprites (VDP R1 = 0xE2) and black border (VDP R7 = 0x01)
        LD B, 0xE2
        LD C, 1
        CALL WRTVDP
        LD B, 0x01
        LD C, 7
        CALL WRTVDP

        ; Init PSG
        CALL GICINI

        ; Upload Pattern Table to all 3 banks
        LD HL, DATA_TILES_PAT
        LD DE, VRAM_PGT0
        LD BC, 2048
        CALL LDIRVM
        LD HL, DATA_TILES_PAT
        LD DE, VRAM_PGT1
        LD BC, 2048
        CALL LDIRVM
        LD HL, DATA_TILES_PAT
        LD DE, VRAM_PGT2
        LD BC, 2048
        CALL LDIRVM

        ; Upload Color Table to all 3 banks
        LD HL, DATA_TILES_CLR
        LD DE, VRAM_CT0
        LD BC, 2048
        CALL LDIRVM
        LD HL, DATA_TILES_CLR
        LD DE, VRAM_CT1
        LD BC, 2048
        CALL LDIRVM
        LD HL, DATA_TILES_CLR
        LD DE, VRAM_CT2
        LD BC, 2048
        CALL LDIRVM

        ; Upload Sprite Patterns
        LD HL, DATA_SPRITES
        LD DE, VRAM_SPT
        LD BC, 192
        CALL LDIRVM

        ; Clear initial session variables
        XOR A
        LD (GAME_MODE), A
        LD (MUTE_FLAG), A
        LD (HI_LO), A
        LD (HI_HI), A
        LD (PREV_RAW), A
        LD (PREV_KEYS), A
        LD (NEED_FLUSH), A
        LD (NEED_SPR), A
        LD A, 1
        LD (START_LV), A
        LD HL, 0x5A3D
        LD (RNG_SEED), HL

        CALL ENTER_TITLE

; ============================================================================
; MAIN LOOP (60Hz VBlank-locked — Blit FIRST right at VBlank for zero tearing!)
; ============================================================================
MAIN_LOOP:
        CALL WAIT_VBLANK

        ; Immediate VBlank VRAM transfers (fast direct-port blitter!)
        LD A, (NEED_SPR)
        OR A
        JR Z, ML_CHK_SCR
        XOR A
        LD (NEED_SPR), A
        CALL FLUSH_SAT_FAST

ML_CHK_SCR:
        LD A, (NEED_FLUSH)
        OR A
        JR Z, ML_TICK
        XOR A
        LD (NEED_FLUSH), A
        CALL FLUSH_SCR_FAST

ML_TICK:
        LD A, (FRAME_CNT)
        INC A
        LD (FRAME_CNT), A

        ; Mix JIFFY into RNG subtly
        LD A, (JIFFY)
        LD HL, RNG_SEED
        XOR (HL)
        LD (HL), A

        ; Check M mute toggle (always available)
        CALL CHECK_GLOBAL_KEYS

        LD A, (GAME_STATE)
        OR A
        JP Z, STATE_TITLE
        CP 1
        JP Z, STATE_PLAY
        CP 2
        JP Z, STATE_PAUSE
        JP STATE_GAMEOVER

; ============================================================================
; STATE 0: TITLE SCREEN
; ============================================================================
ENTER_TITLE:
        XOR A
        LD (GAME_STATE), A
        CALL SILENCE_PSG
        CALL HIDE_SPRITES
        CALL CLEAR_SCR_BUF

        ; Draw top/bottom decorative border bars
        LD HL, SCR_BUF
        LD B, 32
        LD A, T_BORD0
ET_TOP:
        LD (HL), A
        INC HL
        DJNZ ET_TOP

        LD HL, SCR_BUF + (23 * 32)
        LD B, 32
        LD A, T_BORD0 + 2
ET_BOT:
        LD (HL), A
        INC HL
        DJNZ ET_BOT

        ; Title Header
        LD DE, SCR_BUF + (2 * 32) + 6
        LD HL, STR_TITLE_TOP
        CALL DRAW_STR
        LD DE, SCR_BUF + (4 * 32) + 11
        LD HL, STR_TITLE_NAME
        CALL DRAW_STR
        LD DE, SCR_BUF + (6 * 32) + 4
        LD HL, STR_TITLE_SUB
        CALL DRAW_STR

        ; Mode Select Box
        LD DE, SCR_BUF + (8 * 32) + 7
        LD HL, STR_SEL_MODE
        CALL DRAW_STR

        ; Controls Guide
        LD DE, SCR_BUF + (16 * 32) + 3
        LD HL, STR_CTRL1
        CALL DRAW_STR
        LD DE, SCR_BUF + (17 * 32) + 3
        LD HL, STR_CTRL2
        CALL DRAW_STR
        LD DE, SCR_BUF + (18 * 32) + 3
        LD HL, STR_CTRL3
        CALL DRAW_STR

        ; Start Prompt
        LD DE, SCR_BUF + (21 * 32) + 6
        LD HL, STR_PRESS_START
        CALL DRAW_STR

        CALL DRAW_TITLE_SELECTIONS
        LD A, 1
        LD (NEED_FLUSH), A
        RET

DRAW_TITLE_SELECTIONS:
        LD A, (GAME_MODE)
        OR A
        JR NZ, DTM_MIRR
        LD DE, SCR_BUF + (10 * 32) + 7
        LD HL, STR_MODE_NORM_ON
        CALL DRAW_STR
        LD DE, SCR_BUF + (11 * 32) + 7
        LD HL, STR_MODE_MIRR_OFF
        CALL DRAW_STR
        JR DTM_SPD
DTM_MIRR:
        LD DE, SCR_BUF + (10 * 32) + 7
        LD HL, STR_MODE_NORM_OFF
        CALL DRAW_STR
        LD DE, SCR_BUF + (11 * 32) + 7
        LD HL, STR_MODE_MIRR_ON
        CALL DRAW_STR
DTM_SPD:
        LD DE, SCR_BUF + (13 * 32) + 6
        LD HL, STR_START_SPD
        CALL DRAW_STR
        LD A, (START_LV)
        ADD A, 0x60                ; Yellow digit 1..8
        LD (SCR_BUF + (13 * 32) + 23), A
        RET

STATE_TITLE:
        ; Animate top/bottom borders smoothly at 60 FPS on title screen
        LD A, (FRAME_CNT)
        RRA
        RRA
        AND 0x03
        ADD A, T_BORD0
        LD HL, SCR_BUF
        LD B, 32
ST_TB:  LD (HL), A
        INC HL
        DJNZ ST_TB
        LD HL, SCR_BUF + (23 * 32)
        LD B, 32
ST_BB:  LD (HL), A
        INC HL
        DJNZ ST_BB

        ; Blink PRESS SPACE / BTN A every 32 frames
        LD A, (FRAME_CNT)
        AND 0x20
        JR Z, ST_BLINK_ON
        LD DE, SCR_BUF + (21 * 32) + 6
        LD HL, STR_PRESS_BLANK
        CALL DRAW_STR
        JR ST_BLINK_D
ST_BLINK_ON:
        LD DE, SCR_BUF + (21 * 32) + 6
        LD HL, STR_PRESS_START
        CALL DRAW_STR
ST_BLINK_D:
        LD A, 1
        LD (NEED_FLUSH), A

        CALL READ_RAW_INPUT
        ; B = RAW (bit0=L, bit1=R, bit2=A, bit3=U, bit4=D)
        LD A, (PREV_RAW)
        CPL
        AND B
        LD C, A                    ; C = rising edges
        LD A, B
        LD (PREV_RAW), A

        ; Up/Down toggles NORMAL vs MIRROR
        LD A, C
        AND 0x18                   ; U | D
        JR Z, ST_CHK_LR
        LD A, (GAME_MODE)
        XOR 1
        LD (GAME_MODE), A
        LD A, 1
        CALL PLAY_SFX
        CALL DRAW_TITLE_SELECTIONS
        JR ST_DONE

ST_CHK_LR:
        ; Left/Right selects Start Speed LV 1..8
        BIT 0, C
        JR Z, ST_CHK_R
        LD A, (START_LV)
        DEC A
        OR A
        JR NZ, ST_SL_OK
        LD A, 8
ST_SL_OK:
        LD (START_LV), A
        LD A, 1
        CALL PLAY_SFX
        CALL DRAW_TITLE_SELECTIONS
        JR ST_DONE

ST_CHK_R:
        BIT 1, C
        JR Z, ST_CHK_START
        LD A, (START_LV)
        INC A
        CP 9
        JR C, ST_SR_OK
        LD A, 1
ST_SR_OK:
        LD (START_LV), A
        LD A, 1
        CALL PLAY_SFX
        CALL DRAW_TITLE_SELECTIONS
        JR ST_DONE

ST_CHK_START:
        LD A, C
        AND 0x04                   ; Button A / Space / Return / Z
        JR Z, ST_DONE
        CALL START_NEW_GAME
ST_DONE:
        CALL UPDATE_SFX
        JP MAIN_LOOP

; ============================================================================
; START NEW GAME
; ============================================================================
START_NEW_GAME:
        LD A, 1
        LD (GAME_STATE), A

        ; Clear grids (192 bytes)
        LD HL, LEFT_GRID
        LD DE, LEFT_GRID + 1
        LD BC, 191
        LD (HL), 0
        LDIR

        ; Clear input ring (64 bytes)
        LD HL, INPUT_RING
        LD DE, INPUT_RING + 1
        LD BC, 63
        LD (HL), 0
        LDIR

        XOR A
        LD (RING_HEAD), A
        LD (ITEM_LAG_PTS), A
        LD (TARGET_LAG_PT), A
        LD (CUR_LAG_FR), A
        LD (LAG_CONV_CNT), A
        LD (DIST_LO), A
        LD (DIST_HI), A
        LD (SCROLL_SUB), A
        LD (SCROLL_PHASE), A
        LD (SPD_FLASH), A
        LD (DT_L_TMR), A
        LD (DT_R_TMR), A
        LD (BGM_STEP), A
        LD (BGM_TMR), A

        LD A, (START_LV)
        LD (SPD_LV), A
        LD A, 5
        LD (WAVE_CD), A

        LD HL, 200
        LD (NEXT_SPD_LO), HL

        ; Init MAIN runner
        LD IX, MAIN_RUN
        LD (IX + R_X), 28          ; Lane 1 center
        LD (IX + R_JUMP), 0
        LD (IX + R_DASH), 0
        LD (IX + R_DDIR), 0
        LD (IX + R_DCD), 0
        LD (IX + R_INV), 0
        LD (IX + R_HP), 100
        LD (IX + R_SIDE), 0

        ; Init ECHO runner
        LD IX, ECHO_RUN
        LD A, (GAME_MODE)
        OR A
        JR Z, SNG_NORM_X
        LD A, 52                   ; Lane 2 center (mirror of Lane 1)
        JR SNG_SET_EX
SNG_NORM_X:
        LD A, 28
SNG_SET_EX:
        LD (IX + R_X), A
        LD (IX + R_JUMP), 0
        LD (IX + R_DASH), 0
        LD (IX + R_DDIR), 0
        LD (IX + R_DCD), 0
        LD (IX + R_INV), 0
        LD (IX + R_HP), 100
        LD (IX + R_SIDE), 1

        ; Draw initial frame into buffers
        CALL CLEAR_SCR_BUF
        CALL DRAW_STATIC_HUD
        CALL RENDER_TRACKS_TO_BUF
        CALL RENDER_HUD_DYNAMIC
        CALL BUILD_SPRITES
        LD A, 1
        LD (NEED_FLUSH), A
        LD (NEED_SPR), A

        LD A, 5                    ; Start chime
        CALL PLAY_SFX
        RET

; ============================================================================
; STATE 1: GAMEPLAY (60 FPS Smooth Sub-Tile Scroll!)
; ============================================================================
STATE_PLAY:
        ; 1) Check Pause (P or ESC)
        CALL CHECK_PAUSE_KEY
        OR A
        JR Z, SP_CONT
        LD A, 2
        LD (GAME_STATE), A
        CALL SILENCE_PSG
        LD DE, SCR_BUF + (11 * 32) + 13
        LD HL, STR_PAUSED
        CALL DRAW_STR
        LD A, 1
        LD (NEED_FLUSH), A
        JP MAIN_LOOP

SP_CONT:
        ; 2) Read raw input & decode into 64-byte ring buffer
        CALL CAPTURE_INPUT_TO_RING

        ; 3) Compute target lag from HP diff (10% = 1 PT) + items & smooth converge
        CALL UPDATE_LAG_SYSTEM

        ; 4) Extract MAIN_ACT & ECHO_ACT from ring buffer
        CALL FETCH_RUNNER_ACTIONS

        ; 5) Update MAIN & ECHO physics
        LD IX, MAIN_RUN
        LD A, (MAIN_ACT)
        CALL UPDATE_RUNNER

        LD IX, ECHO_RUN
        LD A, (ECHO_ACT)
        CALL UPDATE_RUNNER

        ; 6) Smooth Sub-Pixel Scroll Accumulator (4 phases = 2px steps, up to 480 px/s!)
        XOR A
        LD (TRACK_DIRTY), A
        LD (HUD_DIRTY), A

        LD A, (SPD_LV)
        DEC A
        LD HL, SPEED_STEP_TBL
        LD E, A
        LD D, 0
        ADD HL, DE
        LD B, (HL)                 ; B = quarter-pixels to advance this frame (3..32)

        LD A, (SCROLL_SUB)
        ADD A, B
SP_WRAP_LP:
        CP 32
        JR C, SP_WRAP_DONE
        SUB 32
        PUSH AF
        CALL SCROLL_AND_SPAWN
        LD A, 1
        LD (TRACK_DIRTY), A
        LD (HUD_DIRTY), A
        POP AF
        JR SP_WRAP_LP

SP_WRAP_DONE:
        LD (SCROLL_SUB), A
        ; Compute new phase = (SCROLL_SUB >> 3) & 3 (0, 1, 2, 3 -> 0, 2, 4, 6 px)
        RRCA
        RRCA
        RRCA
        AND 0x03
        LD B, A
        LD A, (SCROLL_PHASE)
        CP B
        JR Z, SP_NO_PH_CHG
        LD A, B
        LD (SCROLL_PHASE), A
        LD A, 1
        LD (TRACK_DIRTY), A
SP_NO_PH_CHG:

        ; 7) Check collisions (items & obstacles) for MAIN and ECHO
        LD IX, MAIN_RUN
        LD HL, LEFT_GRID + (19 * 4)
        CALL CHECK_COLLISION

        LD IX, ECHO_RUN
        LD HL, RIGHT_GRID + (19 * 4)
        CALL CHECK_COLLISION

        ; 8) Check Game Over (either HP == 0)
        LD A, (MAIN_RUN + R_HP)
        OR A
        JR NZ, SP_CHK_ECHO_HP
        XOR A
        LD (FALL_SIDE), A
        CALL ENTER_GAMEOVER
        JP MAIN_LOOP

SP_CHK_ECHO_HP:
        LD A, (ECHO_RUN + R_HP)
        OR A
        JR NZ, SP_RENDER
        LD A, 1
        LD (FALL_SIDE), A
        CALL ENTER_GAMEOVER
        JP MAIN_LOOP

SP_RENDER:
        ; Speed-up flash countdown
        LD A, (SPD_FLASH)
        OR A
        JR Z, SP_NO_FL
        DEC A
        LD (SPD_FLASH), A
        LD A, 1
        LD (HUD_DIRTY), A
SP_NO_FL:
        ; Build SCR_BUF only if track or HUD changed
        LD A, (TRACK_DIRTY)
        OR A
        JR Z, SP_CHK_HUD
        CALL RENDER_TRACKS_TO_BUF
        CALL RENDER_HUD_DYNAMIC
        LD A, 1
        LD (NEED_FLUSH), A
        JR SP_SPR
SP_CHK_HUD:
        LD A, (HUD_DIRTY)
        OR A
        JR Z, SP_SPR
        CALL RENDER_HUD_DYNAMIC
        LD A, 1
        LD (NEED_FLUSH), A
SP_SPR:
        CALL BUILD_SPRITES
        LD A, 1
        LD (NEED_SPR), A
        CALL UPDATE_AUDIO
        JP MAIN_LOOP

; ============================================================================
; STATE 2: PAUSE
; ============================================================================
STATE_PAUSE:
        CALL CHECK_PAUSE_KEY
        OR A
        JR Z, SPA_WAIT
        LD A, 1
        LD (GAME_STATE), A
        CALL RENDER_HUD_DYNAMIC
        LD A, 1
        LD (NEED_FLUSH), A
SPA_WAIT:
        JP MAIN_LOOP

; ============================================================================
; STATE 3: GAME OVER
; ============================================================================
ENTER_GAMEOVER:
        LD A, 3
        LD (GAME_STATE), A
        CALL SILENCE_PSG
        LD A, 6                    ; Game Over jingle
        CALL PLAY_SFX

        ; Update HI-SCORE if DIST > HI
        LD HL, (DIST_LO)
        LD DE, (HI_LO)
        OR A
        SBC HL, DE
        JR C, EGO_NO_HI
        LD HL, (DIST_LO)
        LD (HI_LO), HL
EGO_NO_HI:
        ; Render final HUD & Game Over banner in center
        CALL RENDER_HUD_DYNAMIC
        LD DE, SCR_BUF + (9 * 32) + 11
        LD HL, STR_GAMEOVER_BOX
        CALL DRAW_STR
        LD DE, SCR_BUF + (10 * 32) + 11
        LD HL, STR_GAMEOVER
        CALL DRAW_STR
        LD DE, SCR_BUF + (11 * 32) + 11
        LD A, (FALL_SIDE)
        OR A
        JR NZ, EGO_ECHO
        LD HL, STR_MAIN_DOWN
        JR EGO_WHO
EGO_ECHO:
        LD HL, STR_ECHO_DOWN
EGO_WHO:
        CALL DRAW_STR
        LD DE, SCR_BUF + (12 * 32) + 11
        LD HL, STR_RETRY
        CALL DRAW_STR
        LD DE, SCR_BUF + (13 * 32) + 11
        LD HL, STR_GAMEOVER_BOX
        CALL DRAW_STR
        LD A, 1
        LD (NEED_FLUSH), A
        RET

STATE_GAMEOVER:
        CALL UPDATE_SFX
        CALL READ_RAW_INPUT
        LD A, (PREV_RAW)
        CPL
        AND B
        LD C, A
        LD A, B
        LD (PREV_RAW), A

        ; Space/Btn A = instant restart, Left/Right = back to Title
        LD A, C
        AND 0x04
        JR Z, SGO_CHK_TITLE
        CALL START_NEW_GAME
        JP MAIN_LOOP
SGO_CHK_TITLE:
        LD A, C
        AND 0x03
        JR Z, SGO_DONE
        CALL ENTER_TITLE
SGO_DONE:
        JP MAIN_LOOP

; ============================================================================
; INPUT READING & 64-BYTE RING BUFFER (BIOS-Register-Safe via RAM TMP_A)
; ============================================================================
READ_RAW_INPUT:
        XOR A
        LD (TMP_A), A

        ; 1) Keyboard Row 8: bit0=SPACE, bit4=LEFT, bit5=UP, bit6=DOWN, bit7=RIGHT (0=pressed)
        LD A, 8
        CALL SNSMAT
        LD C, A
        LD A, (TMP_A)
        BIT 0, C
        JR NZ, RRI_K1
        SET 2, A                   ; SPACE -> Button A
RRI_K1: BIT 4, C
        JR NZ, RRI_K2
        SET 0, A                   ; LEFT
RRI_K2: BIT 5, C
        JR NZ, RRI_K3
        SET 3, A                   ; UP
RRI_K3: BIT 6, C
        JR NZ, RRI_K4
        SET 4, A                   ; DOWN
RRI_K4: BIT 7, C
        JR NZ, RRI_K5
        SET 1, A                   ; RIGHT
RRI_K5: LD (TMP_A), A

        ; 2) Keyboard Row 7 bit 7 = RETURN (also acts as Button A)
        LD A, 7
        CALL SNSMAT
        BIT 7, A
        JR NZ, RRI_K6
        LD A, (TMP_A)
        SET 2, A
        LD (TMP_A), A

RRI_K6:
        ; 3) Keyboard Row 5 bit 7 = 'Z' (also acts as Button A)
        LD A, 5
        CALL SNSMAT
        BIT 7, A
        JR NZ, RRI_JOY
        LD A, (TMP_A)
        SET 2, A
        LD (TMP_A), A

RRI_JOY:
        ; 4) Joystick 1 direction via GTSTCK(1)
        LD A, 1
        CALL GTSTCK
        CALL DECODE_STICK_TO_TMPA

        ; 5) Joystick 1 Trigger A via GTTRIG(1)
        LD A, 1
        CALL GTTRIG
        OR A
        JR Z, RRI_DONE
        LD A, (TMP_A)
        SET 2, A
        LD (TMP_A), A

RRI_DONE:
        LD A, (TMP_A)
        LD B, A
        RET

DECODE_STICK_TO_TMPA:
        OR A
        RET Z
        LD C, A
        LD A, (TMP_A)
        LD B, A
        LD A, C
        CP 1
        JR Z, DST_U
        CP 2
        JR Z, DST_UR
        CP 3
        JR Z, DST_R
        CP 4
        JR Z, DST_DR
        CP 5
        JR Z, DST_D
        CP 6
        JR Z, DST_DL
        CP 7
        JR Z, DST_L
        CP 8
        JR Z, DST_UL
        RET
DST_U:  SET 3, B
        JR DST_SV
DST_UR: SET 3, B
        SET 1, B
        JR DST_SV
DST_R:  SET 1, B
        JR DST_SV
DST_DR: SET 4, B
        SET 1, B
        JR DST_SV
DST_D:  SET 4, B
        JR DST_SV
DST_DL: SET 4, B
        SET 0, B
        JR DST_SV
DST_L:  SET 0, B
        JR DST_SV
DST_UL: SET 3, B
        SET 0, B
DST_SV: LD A, B
        LD (TMP_A), A
        RET

CAPTURE_INPUT_TO_RING:
        CALL READ_RAW_INPUT        ; B = current raw bits
        LD A, (PREV_RAW)
        CPL
        AND B
        LD C, A                    ; C = rising edge bits
        LD A, B
        LD (PREV_RAW), A

        ; Decrement double-tap timers
        LD A, (DT_L_TMR)
        OR A
        JR Z, CITR_DR
        DEC A
        LD (DT_L_TMR), A
CITR_DR:
        LD A, (DT_R_TMR)
        OR A
        JR Z, CITR_BUILD
        DEC A
        LD (DT_R_TMR), A

CITR_BUILD:
        LD A, B
        AND 0x03
        LD D, A
        LD A, C
        AND 0x04
        OR D
        LD D, A
        ; Bit 5 = JUMP_HOLD (Button A currently held -> variable jump hang-time!)
        BIT 2, B
        JR Z, CITR_NO_JH
        SET 5, D
CITR_NO_JH:

        ; Double-tap Left detection
        BIT 0, C
        JR Z, CITR_CHK_R
        LD A, (DT_L_TMR)
        OR A
        JR Z, CITR_SET_DL
        SET 3, D                   ; DASH_L_TRIG!
        XOR A
        LD (DT_L_TMR), A
        JR CITR_CHK_R
CITR_SET_DL:
        LD A, 12
        LD (DT_L_TMR), A

CITR_CHK_R:
        BIT 1, C
        JR Z, CITR_STORE
        LD A, (DT_R_TMR)
        OR A
        JR Z, CITR_SET_DR
        SET 4, D                   ; DASH_R_TRIG!
        XOR A
        LD (DT_R_TMR), A
        JR CITR_STORE
CITR_SET_DR:
        LD A, 12
        LD (DT_R_TMR), A

CITR_STORE:
        LD A, (RING_HEAD)
        INC A
        AND 0x3F
        LD (RING_HEAD), A
        LD HL, INPUT_RING
        LD E, A
        LD B, 0
        LD C, E
        ADD HL, BC
        LD (HL), D
        RET

; ============================================================================
; BIDIRECTIONAL LAG SYSTEM (HP diff 10% = 1 PT + item_lag_pts)
; ============================================================================
UPDATE_LAG_SYSTEM:
        LD A, (MAIN_RUN + R_HP)
        LD B, A
        LD A, (ECHO_RUN + R_HP)
        LD C, A
        LD A, B
        SUB C                      ; A = signed diff (-100..+100)
        CALL DIV_SIGNED_10         ; A = signed hp_lag_pts (-10..+10)

        LD B, A
        LD A, (ITEM_LAG_PTS)
        ADD A, B

        ; Clamp to [-10, +10]
        BIT 7, A
        JR NZ, ULS_NEG
        CP 11
        JR C, ULS_CLAMPED
        LD A, 10
        JR ULS_CLAMPED
ULS_NEG:
        CP 0xF6
        JR NC, ULS_CLAMPED
        LD A, 0xF6
ULS_CLAMPED:
        LD B, A
        LD A, (TARGET_LAG_PT)
        CP B
        JR Z, ULS_SAME_PT
        LD A, B
        LD (TARGET_LAG_PT), A
        LD A, 1
        LD (HUD_DIRTY), A
ULS_SAME_PT:
        ; target_frames = TARGET_LAG_PT * 3
        LD A, (TARGET_LAG_PT)
        LD B, A
        ADD A, A
        ADD A, B
        LD C, A

        ; Smooth converge CUR_LAG_FR every 4 frames
        LD A, (LAG_CONV_CNT)
        INC A
        AND 0x03
        LD (LAG_CONV_CNT), A
        RET NZ

        LD A, (CUR_LAG_FR)
        CP C
        RET Z
        SUB C
        JP PE, ULS_OVF
        BIT 7, A
        JR NZ, ULS_INC
        JR ULS_DEC
ULS_OVF:
        BIT 7, A
        JR Z, ULS_INC
ULS_DEC:
        LD A, (CUR_LAG_FR)
        DEC A
        LD (CUR_LAG_FR), A
        RET
ULS_INC:
        LD A, (CUR_LAG_FR)
        INC A
        LD (CUR_LAG_FR), A
        RET

DIV_SIGNED_10:
        OR A
        RET Z
        BIT 7, A
        JR NZ, DS10_NEG
        LD B, 0
DS10_PLP:
        CP 10
        JR C, DS10_PDONE
        SUB 10
        INC B
        JR DS10_PLP
DS10_PDONE:
        LD A, B
        RET
DS10_NEG:
        NEG
        LD B, 0
DS10_NLP:
        CP 10
        JR C, DS10_NDONE
        SUB 10
        INC B
        JR DS10_NLP
DS10_NDONE:
        LD A, B
        NEG
        RET

FETCH_RUNNER_ACTIONS:
        LD A, (CUR_LAG_FR)
        BIT 7, A
        JR NZ, FRA_LEAD

        ; DELAY (LAG >= 0): MAIN = head, ECHO = head - lag
        LD B, A
        LD A, (RING_HEAD)
        CALL READ_RING_AT_A
        LD (MAIN_ACT), A

        LD A, (RING_HEAD)
        SUB B
        AND 0x3F
        CALL READ_RING_AT_A
        JR FRA_APPLY_MIRROR

FRA_LEAD:
        ; LEAD (LAG < 0): ECHO = head, MAIN = head - |lag|
        NEG
        LD B, A
        LD A, (RING_HEAD)
        SUB B
        AND 0x3F
        CALL READ_RING_AT_A
        LD (MAIN_ACT), A

        LD A, (RING_HEAD)
        CALL READ_RING_AT_A

FRA_APPLY_MIRROR:
        LD B, A
        LD A, (GAME_MODE)
        OR A
        JR Z, FRA_STORE_ECHO
        ; Mirror mode: preserve bit2 (JUMP_TRIG) & bit5 (JUMP_HOLD), swap L/R & DASH
        LD A, B
        AND 0x24
        LD C, A
        BIT 0, B
        JR Z, FM1
        SET 1, C
FM1:    BIT 1, B
        JR Z, FM2
        SET 0, C
FM2:    BIT 3, B
        JR Z, FM3
        SET 4, C
FM3:    BIT 4, B
        JR Z, FM4
        SET 3, C
FM4:    LD B, C
FRA_STORE_ECHO:
        LD A, B
        LD (ECHO_ACT), A
        RET

READ_RING_AT_A:
        LD HL, INPUT_RING
        LD E, A
        LD D, 0
        ADD HL, DE
        LD A, (HL)
        RET

; ============================================================================
; RUNNER PHYSICS (Speed-Adaptive Steer & Side-Dash for High Speeds!)
; ============================================================================
UPDATE_RUNNER:
        LD B, A                    ; B = Action Byte

        LD A, (IX + R_INV)
        OR A
        JR Z, UR_DCD
        DEC A
        LD (IX + R_INV), A

UR_DCD:
        LD A, (IX + R_DCD)
        OR A
        JR Z, UR_JUMP
        DEC A
        LD (IX + R_DCD), A

UR_JUMP:
        LD A, (IX + R_JUMP)
        OR A
        JR Z, UR_CHK_JUMP_TRIG
        ; Variable Jump Hang-Time:
        ;   BTN A held (bit 5): +1/frame, and apex (9..15) holds 2x longer (~33f = 0.55s)
        ;   BTN A released    : after launch (>=4), fast-cut +2/frame (~14f = 0.23s)
        BIT 5, B
        JR Z, UR_J_REL
        ; Held: extend hang-time at apex (9..15) on even frames
        CP 9
        JR C, UR_J_INC1
        CP 16
        JR NC, UR_J_INC1
        LD C, A
        LD A, (FRAME_CNT)
        AND 1
        LD A, C
        JR Z, UR_SET_J             ; Hold apex 1 extra frame
UR_J_INC1:
        INC A
        JR UR_J_CHK_END
UR_J_REL:
        CP 4
        JR C, UR_J_INC1
        ADD A, 2                   ; Short hop / early release -> faster descent
UR_J_CHK_END:
        CP 27
        JR C, UR_SET_J
        XOR A
UR_SET_J:
        LD (IX + R_JUMP), A
        JR UR_DASH

UR_CHK_JUMP_TRIG:
        BIT 2, B
        JR Z, UR_DASH
        LD (IX + R_JUMP), 1
        LD A, 2                    ; Jump SFX
        CALL PLAY_SFX

UR_DASH:
        LD A, (IX + R_DASH)
        OR A
        JR Z, UR_CHK_DASH_TRIG
        ; Side-dash step: 4px/f at LV 5..8, 3px/f at LV 1..4
        LD A, (SPD_LV)
        CP 5
        LD D, 3
        JR C, UR_DS_OK
        LD D, 4
UR_DS_OK:
        LD A, (IX + R_X)
        LD C, (IX + R_DDIR)
        BIT 7, C
        JR NZ, UR_DASH_LSTEP
        ADD A, D
        CP 81
        JR C, UR_DASH_SX
        LD A, 80
        JR UR_DASH_SX
UR_DASH_LSTEP:
        SUB D
        JR NC, UR_DASH_SX
        XOR A
UR_DASH_SX:
        LD (IX + R_X), A
        LD A, (IX + R_DASH)
        DEC A
        LD (IX + R_DASH), A
        RET

UR_CHK_DASH_TRIG:
        LD A, (IX + R_DCD)
        OR A
        JR NZ, UR_WALK
        ; Dash duration: 6f at LV 5..8 (6*4=24px), 8f at LV 1..4 (8*3=24px)
        LD A, (SPD_LV)
        CP 5
        LD D, 8
        JR C, UR_DD_OK
        LD D, 6
UR_DD_OK:
        BIT 3, B                   ; DASH_L
        JR Z, UR_CHK_DR
        LD (IX + R_DASH), D
        LD (IX + R_DDIR), 0xFF
        LD (IX + R_DCD), 12
        LD A, 3
        CALL PLAY_SFX
        RET
UR_CHK_DR:
        BIT 4, B                   ; DASH_R
        JR Z, UR_WALK
        LD (IX + R_DASH), D
        LD (IX + R_DDIR), 0x01
        LD (IX + R_DCD), 12
        LD A, 3
        CALL PLAY_SFX
        RET

UR_WALK:
        ; Steer speed: 3px/f at LV 5..8, 2px/f at LV 1..4
        LD A, (SPD_LV)
        CP 5
        LD D, 2
        JR C, UR_WS_OK
        LD D, 3
UR_WS_OK:
        BIT 0, B                   ; LEFT
        JR Z, UR_WALK_R
        LD A, (IX + R_X)
        SUB D
        JR NC, UR_WL_OK
        XOR A
UR_WL_OK:
        LD (IX + R_X), A
        RET
UR_WALK_R:
        BIT 1, B                   ; RIGHT
        RET Z
        LD A, (IX + R_X)
        ADD A, D
        CP 81
        JR C, UR_WR_OK
        LD A, 80
UR_WR_OK:
        LD (IX + R_X), A
        RET

; ============================================================================
; TRACK SCROLLING & FAIR PROCEDURAL GENERATOR
; ============================================================================
SCROLL_AND_SPAWN:
        ; Increment distance by +2m
        LD HL, (DIST_LO)
        INC HL
        INC HL
        LD (DIST_LO), HL

        ; Check speed level up every 200m (up to LV 8)
        LD A, (SPD_LV)
        CP 8
        JR NC, SAS_SHIFT
        LD DE, (NEXT_SPD_LO)
        OR A
        SBC HL, DE
        JR C, SAS_SHIFT
        LD A, (SPD_LV)
        INC A
        LD (SPD_LV), A
        LD A, 45
        LD (SPD_FLASH), A
        LD HL, (NEXT_SPD_LO)
        LD DE, 200
        ADD HL, DE
        LD (NEXT_SPD_LO), HL
        LD A, 5
        CALL PLAY_SFX

SAS_SHIFT:
        LD HL, LEFT_GRID + 91
        LD DE, LEFT_GRID + 95
        LD BC, 92
        LDDR

        LD HL, RIGHT_GRID + 91
        LD DE, RIGHT_GRID + 95
        LD BC, 92
        LDDR

        XOR A
        LD (TMP_ROW), A
        LD (TMP_ROW + 1), A
        LD (TMP_ROW + 2), A
        LD (TMP_ROW + 3), A

        LD A, (WAVE_CD)
        OR A
        JR Z, SAS_SPAWN_WAVE
        DEC A
        LD (WAVE_CD), A
        ; Never spawn an item on the row immediately after an obstacle (keeps 2px overflow clean!)
        CP 2
        JP C, SAS_COPY_ROW
        CALL NEXT_RNG
        AND 0x07
        JP NZ, SAS_COPY_ROW
        CALL SPAWN_ITEM_IN_ROW
        JP SAS_COPY_ROW

SAS_SPAWN_WAVE:
        LD A, (SPD_LV)
        DEC A
        LD HL, WAVE_GAP_TBL
        LD E, A
        LD D, 0
        ADD HL, DE
        LD A, (HL)
        LD (WAVE_CD), A

        CALL NEXT_RNG
        AND 0x03
        OR A
        JR Z, PAT_LOW_HURDLE
        CP 1
        JR Z, PAT_PILLAR_PAIR
        CP 2
        JR Z, PAT_WIDE_GATE
        JR PAT_PIT_BAR

PAT_LOW_HURDLE:
        CALL NEXT_RNG
        AND 0x03
        LD B, A
        LD C, C_LOWBAR
        CALL FILL_EXCEPT_B
        JR SAS_COPY_ROW

PAT_PILLAR_PAIR:
        CALL NEXT_RNG
        AND 0x03
        LD HL, TMP_ROW
        LD E, A
        LD D, 0
        ADD HL, DE
        LD (HL), C_PILLAR
        CALL NEXT_RNG
        AND 0x03
        LD HL, TMP_ROW
        LD E, A
        LD D, 0
        ADD HL, DE
        LD (HL), C_PILLAR
        JR SAS_COPY_ROW

PAT_WIDE_GATE:
        CALL NEXT_RNG
        AND 0x03
        LD B, A
        LD C, C_PILLAR
        CALL FILL_EXCEPT_B
        JR SAS_COPY_ROW

PAT_PIT_BAR:
        CALL NEXT_RNG
        AND 0x03
        LD B, A
        LD C, C_PIT
        CALL FILL_EXCEPT_B
        JR SAS_COPY_ROW

SPAWN_ITEM_IN_ROW:
        CALL NEXT_RNG
        AND 0x03
        LD HL, TMP_ROW
        LD E, A
        LD D, 0
        ADD HL, DE
        CALL NEXT_RNG
        AND 0x03
        ADD A, C_ISYNC
        LD (HL), A
        RET

FILL_EXCEPT_B:
        LD HL, TMP_ROW
        LD E, 0
FEB_LP:
        LD A, E
        CP B
        JR Z, FEB_SKIP
        LD (HL), C
FEB_SKIP:
        INC HL
        INC E
        LD A, E
        CP 4
        JR C, FEB_LP
        RET

SAS_COPY_ROW:
        LD HL, TMP_ROW
        LD DE, LEFT_GRID
        LD BC, 4
        LDIR

        LD A, (GAME_MODE)
        OR A
        JR NZ, SAS_COPY_MIRR
        LD HL, TMP_ROW
        LD DE, RIGHT_GRID
        LD BC, 4
        LDIR
        RET
SAS_COPY_MIRR:
        LD A, (TMP_ROW + 3)
        LD (RIGHT_GRID + 0), A
        LD A, (TMP_ROW + 2)
        LD (RIGHT_GRID + 1), A
        LD A, (TMP_ROW + 1)
        LD (RIGHT_GRID + 2), A
        LD A, (TMP_ROW + 0)
        LD (RIGHT_GRID + 3), A
        RET

; ============================================================================
; COLLISION DETECTION (IX = Runner, HL = Grid Row 19 base)
; ============================================================================
CHECK_COLLISION:
        LD A, (IX + R_X)
        ADD A, 8
        LD E, 0
        CP 24
        JR C, CC_LANE_OK
        INC E
        CP 48
        JR C, CC_LANE_OK
        INC E
        CP 72
        JR C, CC_LANE_OK
        INC E
CC_LANE_OK:
        LD D, 0
        ADD HL, DE
        LD A, (HL)
        OR A
        RET Z

        CP C_ISYNC
        JR C, CC_OBSTACLE

        ; Consume item
        LD (HL), 0
        LD B, A
        LD A, 1
        LD (TRACK_DIRTY), A
        LD (HUD_DIRTY), A
        LD A, B

        CP C_ISYNC
        JR Z, CC_ITEM_SYNC
        CP C_ILAGP
        JR Z, CC_ITEM_LAGP
        CP C_ILAGM
        JR Z, CC_ITEM_LAGM
        ; C_IMED (+10% HP)
        LD A, (IX + R_HP)
        CP 100
        JR NC, CC_MED_SFX
        ADD A, 10
        LD (IX + R_HP), A
CC_MED_SFX:
        LD A, 4
        CALL PLAY_SFX
        RET

CC_ITEM_SYNC:
        XOR A
        LD (ITEM_LAG_PTS), A
        LD A, 4
        CALL PLAY_SFX
        RET

CC_ITEM_LAGP:
        LD A, (ITEM_LAG_PTS)
        ADD A, 2
        BIT 7, A
        JR NZ, CC_LP_ST
        CP 11
        JR C, CC_LP_ST
        LD A, 10
CC_LP_ST:
        LD (ITEM_LAG_PTS), A
        LD A, 1
        CALL PLAY_SFX
        RET

CC_ITEM_LAGM:
        LD A, (ITEM_LAG_PTS)
        SUB 2
        BIT 7, A
        JR Z, CC_LM_ST
        CP 0xF6
        JR NC, CC_LM_ST
        LD A, 0xF6
CC_LM_ST:
        LD (ITEM_LAG_PTS), A
        LD A, 1
        CALL PLAY_SFX
        RET

CC_OBSTACLE:
        CP C_PILLAR
        JR Z, CC_DO_HIT
        LD A, (IX + R_JUMP)
        OR A
        RET NZ                     ; Jumped over Low Barrier or Pit!

CC_DO_HIT:
        LD A, (IX + R_INV)
        OR A
        RET NZ

        LD A, (IX + R_HP)
        SUB 10
        JR NC, CC_HP_OK
        XOR A
CC_HP_OK:
        LD (IX + R_HP), A
        LD (IX + R_INV), 45
        LD A, 1
        LD (HUD_DIRTY), A

        LD A, (IX + R_SIDE)
        OR A
        JR NZ, CC_SFX_R
        LD A, 7
        CALL PLAY_SFX
        RET
CC_SFX_R:
        LD A, 8
        CALL PLAY_SFX
        RET

; ============================================================================
; 4-PHASE SMOOTH-SCROLL TRACK RENDERER (2px Vertical Precision!)
; ============================================================================
DRAW_STATIC_HUD:
        LD DE, SCR_BUF + (0 * 32) + 14
        LD HL, STR_HUD_DIST
        CALL DRAW_STR
        LD DE, SCR_BUF + (3 * 32) + 14
        LD HL, STR_HUD_SPD
        CALL DRAW_STR
        LD DE, SCR_BUF + (6 * 32) + 14
        LD HL, STR_HUD_MODE
        CALL DRAW_STR
        LD DE, SCR_BUF + (7 * 32) + 14
        LD A, (GAME_MODE)
        OR A
        JR NZ, DSH_M
        LD HL, STR_HUD_NORM
        JR DSH_MS
DSH_M:  LD HL, STR_HUD_MIRR
DSH_MS: CALL DRAW_STR

        LD DE, SCR_BUF + (9 * 32) + 14
        LD HL, STR_HUD_LAG
        CALL DRAW_STR
        LD DE, SCR_BUF + (13 * 32) + 14
        LD HL, STR_HUD_MAIN
        CALL DRAW_STR
        LD DE, SCR_BUF + (16 * 32) + 14
        LD HL, STR_HUD_ECHO
        CALL DRAW_STR
        LD DE, SCR_BUF + (19 * 32) + 15
        LD HL, STR_HUD_HI
        CALL DRAW_STR
        RET

RENDER_TRACKS_TO_BUF:
        XOR A
        LD (CUR_ROW_IDX), A
        LD HL, SCR_BUF
RTB_ROW_LP:
        PUSH HL

        ; Col 0: Left smooth-scrolling border (T_BORD0 + phase)
        LD A, (SCROLL_PHASE)
        ADD A, T_BORD0
        LD (HL), A
        INC HL

        ; Col 1..12: Left Track (4 lanes * 3 tiles)
        LD A, (CUR_ROW_IDX)
        ADD A, A
        ADD A, A                   ; row * 4
        LD E, A
        LD D, 0
        LD IX, LEFT_GRID
        ADD IX, DE
        CALL RENDER_4_LANES_SMOOTH

        ; Skip Center HUD (6 cols: 13..18)
        LD DE, 6
        ADD HL, DE

        ; Col 19..30: Right Track (4 lanes * 3 tiles)
        LD A, (CUR_ROW_IDX)
        ADD A, A
        ADD A, A
        LD E, A
        LD D, 0
        LD IX, RIGHT_GRID
        ADD IX, DE
        CALL RENDER_4_LANES_SMOOTH

        ; Col 31: Right smooth-scrolling border
        LD A, (SCROLL_PHASE)
        ADD A, T_BORD0
        LD (HL), A

        POP HL
        LD DE, 32
        ADD HL, DE
        LD A, (CUR_ROW_IDX)
        INC A
        LD (CUR_ROW_IDX), A
        CP 24
        JR C, RTB_ROW_LP
        RET

; Render 4 lanes at (HL) from (IX+0..3) using 4-phase pre-shifted TOP/BOT tiles!
; Uses C = SCROLL_PHASE, E = T_LANE0 + phase
RENDER_4_LANES_SMOOTH:
        LD A, (SCROLL_PHASE)
        LD C, A                    ; C = phase (0..3)
        ADD A, T_LANE0
        LD E, A                    ; E = T_LANE0 + phase
        LD B, 4
R4S_LP:
        LD A, (IX + 0)
        OR A
        JR Z, R4S_CHK_ABOVE

        ; Current cell != 0 -> draw TOP tile = 0x88 + cell*8 + phase
        LD D, A                    ; D = cell type (1..7)
        ADD A, A
        ADD A, A
        ADD A, A                   ; cell * 8
        ADD A, 0x88
        ADD A, C                   ; + phase
        JR R4S_EMIT_CELL

R4S_CHK_ABOVE:
        ; If phase == 0 or row == 0 -> empty road
        LD A, C
        OR A
        JR Z, R4S_EMPTY
        LD A, (CUR_ROW_IDX)
        OR A
        JR Z, R4S_EMPTY
        LD A, (IX - 4)             ; Cell immediately above
        OR A
        JR Z, R4S_EMPTY

        ; Above cell != 0 -> draw BOT overflow tile = 0x88 + above*8 + 4 + phase
        LD D, A                    ; D = above cell type (1..7)
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, 0x8C                ; 0x88 + 4
        ADD A, C                   ; + phase

R4S_EMIT_CELL:
        ; A = tile ID to emit, D = cell type (1..3 = 3-wide obstacle, 4..7 = centered item)
        BIT 2, D                   ; 4..7 has bit 2 set!
        JR NZ, R4S_ITEM
        LD (HL), A
        INC HL
        LD (HL), A
        INC HL
        LD (HL), A
        INC HL
        JR R4S_NEXT

R4S_ITEM:
        LD (HL), E                 ; lane divider
        INC HL
        LD (HL), A                 ; centered smooth-scrolled item
        INC HL
        LD (HL), T_ROAD
        INC HL
        JR R4S_NEXT

R4S_EMPTY:
        LD (HL), E                 ; lane divider
        INC HL
        LD (HL), T_ROAD
        INC HL
        LD (HL), T_ROAD
        INC HL

R4S_NEXT:
        INC IX
        DJNZ R4S_LP
        RET

RENDER_HUD_DYNAMIC:
        ; Row 1: DIST (5 digits + 'M') at col 13..18
        LD HL, (DIST_LO)
        LD DE, SCR_BUF + (1 * 32) + 13
        CALL DRAW_DEC5_M

        ; Row 4: SPD LV X (or "UP!!" flash)
        LD A, (SPD_FLASH)
        AND 0x08
        JR Z, RHD_SPD_NORM
        LD DE, SCR_BUF + (4 * 32) + 14
        LD HL, STR_HUD_UP
        CALL DRAW_STR
        JR RHD_LAG
RHD_SPD_NORM:
        LD DE, SCR_BUF + (4 * 32) + 14
        LD HL, STR_HUD_LV
        CALL DRAW_STR
        LD A, (SPD_LV)
        ADD A, '0'
        LD (SCR_BUF + (4 * 32) + 17), A

RHD_LAG:
        LD A, (TARGET_LAG_PT)
        OR A
        JR Z, RHD_LAG_ZERO
        BIT 7, A
        JR NZ, RHD_LAG_NEG
        LD B, A
        LD DE, SCR_BUF + (10 * 32) + 13
        LD A, '+'
        LD (DE), A
        INC DE
        LD A, B
        CP 10
        JR C, RHD_LP_1D
        LD A, 0x61
        LD (DE), A
        INC DE
        LD A, 0x60
        LD (DE), A
        INC DE
        JR RHD_LAG_PT_SFX
RHD_LP_1D:
        LD A, T_SPACE
        LD (DE), A
        INC DE
        LD A, B
        ADD A, 0x60
        LD (DE), A
        INC DE
        JR RHD_LAG_PT_SFX

RHD_LAG_NEG:
        NEG
        LD B, A
        LD DE, SCR_BUF + (10 * 32) + 13
        LD A, '-'
        LD (DE), A
        INC DE
        LD A, B
        CP 10
        JR C, RHD_LN_1D
        LD A, 0x6B
        LD (DE), A
        INC DE
        LD A, 0x6A
        LD (DE), A
        INC DE
        JR RHD_LAG_PT_SFX
RHD_LN_1D:
        LD A, T_SPACE
        LD (DE), A
        INC DE
        LD A, B
        ADD A, 0x6A
        LD (DE), A
        INC DE
RHD_LAG_PT_SFX:
        LD A, ' '
        LD (DE), A
        INC DE
        LD A, 'P'
        LD (DE), A
        INC DE
        LD A, 'T'
        LD (DE), A
        JR RHD_LAG_BAR

RHD_LAG_ZERO:
        LD DE, SCR_BUF + (10 * 32) + 13
        LD HL, STR_HUD_SYNC0
        CALL DRAW_STR

RHD_LAG_BAR:
        LD HL, SCR_BUF + (11 * 32) + 13
        LD (HL), T_G_EMP
        INC HL
        LD (HL), T_G_EMP
        INC HL
        LD (HL), T_G_MID
        INC HL
        LD (HL), T_G_EMP
        INC HL
        LD (HL), T_G_EMP

        LD A, (TARGET_LAG_PT)
        OR A
        JR Z, RHD_HP
        BIT 7, A
        JR NZ, RHD_BAR_NEG
        LD A, T_G_YEL
        LD (SCR_BUF + (11 * 32) + 16), A
        LD A, (TARGET_LAG_PT)
        CP 4
        JR C, RHD_HP
        LD A, T_G_YEL
        LD (SCR_BUF + (11 * 32) + 17), A
        JR RHD_HP
RHD_BAR_NEG:
        NEG
        LD B, A
        LD A, T_G_RED
        LD (SCR_BUF + (11 * 32) + 14), A
        LD A, B
        CP 4
        JR C, RHD_HP
        LD A, T_G_RED
        LD (SCR_BUF + (11 * 32) + 13), A

RHD_HP:
        LD A, (MAIN_RUN + R_HP)
        LD DE, SCR_BUF + (14 * 32) + 14
        CALL DRAW_HP_PCT

        LD A, (ECHO_RUN + R_HP)
        LD DE, SCR_BUF + (17 * 32) + 14
        CALL DRAW_HP_PCT

        LD HL, (HI_LO)
        LD DE, SCR_BUF + (20 * 32) + 13
        CALL DRAW_DEC5_M

        LD DE, SCR_BUF + (22 * 32) + 14
        LD A, (MUTE_FLAG)
        OR A
        JR NZ, RHD_MUTED
        LD HL, STR_SND_ON
        JR RHD_SND_D
RHD_MUTED:
        LD HL, STR_SND_OFF
RHD_SND_D:
        CALL DRAW_STR
        RET

DRAW_HP_PCT:
        CP 100
        JR NZ, DHP_LT100
        LD A, '1'
        LD (DE), A
        INC DE
        LD A, '0'
        LD (DE), A
        INC DE
        LD (DE), A
        INC DE
        LD A, '%'
        LD (DE), A
        RET
DHP_LT100:
        LD B, A
        LD A, T_SPACE
        LD (DE), A
        INC DE
        LD A, B
        LD C, 0
DHP_LP: CP 10
        JR C, DHP_D
        SUB 10
        INC C
        JR DHP_LP
DHP_D:  LD B, A
        LD A, C
        OR A
        JR Z, DHP_ZERO_T
        ADD A, '0'
        JR DHP_ST_T
DHP_ZERO_T:
        LD A, T_SPACE
DHP_ST_T:
        LD (DE), A
        INC DE
        LD A, B
        ADD A, '0'
        LD (DE), A
        INC DE
        LD A, '%'
        LD (DE), A
        RET

DRAW_DEC5_M:
        PUSH DE
        LD IX, NUM_BUF
        LD DE, 10000
        CALL DEC_DIGIT
        LD DE, 1000
        CALL DEC_DIGIT
        LD DE, 100
        CALL DEC_DIGIT
        LD DE, 10
        CALL DEC_DIGIT
        LD A, L
        ADD A, '0'
        LD (IX + 0), A
        POP DE
        LD HL, NUM_BUF
        LD BC, 5
        LDIR
        LD A, 'M'
        LD (DE), A
        RET

DEC_DIGIT:
        LD B, '0'
DD_LP:  OR A
        SBC HL, DE
        JR C, DD_DONE
        INC B
        JR DD_LP
DD_DONE:
        ADD HL, DE
        LD (IX + 0), B
        INC IX
        RET

; ============================================================================
; HARDWARE SPRITES (4 SPRITES MAX ON ANY SCANLINE)
; ============================================================================
BUILD_SPRITES:
        LD IY, SAT_BUF

        LD IX, MAIN_RUN
        LD D, 8
        LD E, 0x07                 ; Cyan
        CALL WRITE_RUNNER_SPRITES

        LD IX, ECHO_RUN
        LD D, 152
        LD E, 0x0B                 ; Light Yellow
        CALL WRITE_RUNNER_SPRITES

        LD (IY + 0), 0xD0
        RET

WRITE_RUNNER_SPRITES:
        LD A, (IX + R_INV)
        AND 0x04
        JR Z, WRS_VIS
        LD (IY + 0), 200
        LD (IY + 1), 0
        LD (IY + 2), 0
        LD (IY + 3), 0
        JR WRS_SHADOW

WRS_VIS:
        LD A, (IX + R_JUMP)
        LD HL, JUMP_Y_TBL
        LD C, A
        LD B, 0
        ADD HL, BC
        LD A, 144
        SUB (HL)
        LD (IY + 0), A

        LD A, (IX + R_X)
        ADD A, D
        LD (IY + 1), A

        LD A, (IX + R_JUMP)
        OR A
        JR Z, WRS_CHK_D
        LD A, 8
        JR WRS_SET_P
WRS_CHK_D:
        LD A, (IX + R_DASH)
        OR A
        JR Z, WRS_RUN_ANIM
        LD A, (IX + R_DDIR)
        BIT 7, A
        JR NZ, WRS_DL
        LD A, 16
        JR WRS_SET_P
WRS_DL: LD A, 12
        JR WRS_SET_P
WRS_RUN_ANIM:
        LD A, (FRAME_CNT)
        AND 0x04
        JR Z, WRS_SET_P
        LD A, 4
WRS_SET_P:
        LD (IY + 2), A
        LD (IY + 3), E

WRS_SHADOW:
        LD (IY + 4), 146
        LD A, (IX + R_X)
        ADD A, D
        LD (IY + 5), A
        LD (IY + 6), 20
        LD (IY + 7), 0x04

        LD BC, 8
        ADD IY, BC
        RET

HIDE_SPRITES:
        LD A, 0xD0
        LD HL, VRAM_SAT
        CALL WRTVRM
        RET

; ============================================================================
; FAST DIRECT-PORT VDP BLITTERS (32 T-STATES/BYTE — 100% TMS9918A SAFE!)
; ============================================================================
CLEAR_SCR_BUF:
        LD HL, SCR_BUF
        LD DE, SCR_BUF + 1
        LD BC, 767
        LD (HL), T_SPACE
        LDIR
        RET

; Fast 768-byte Name Table blit to VRAM 0x1800
FLUSH_SCR_FAST:
        DI
        LD A, 0x00                 ; VRAM_PNT lo (0x1800)
        OUT (0x99), A
        LD A, 0x58                 ; VRAM_PNT hi | 0x40 (0x18 | 0x40 = 0x58)
        OUT (0x99), A
        LD HL, SCR_BUF
        LD C, 0x98
        LD D, 3                    ; 3 * 256 = 768 bytes
        LD B, 0
FSF_LP:
        OUTI                       ; 16 T
        NOP                        ;  4 T
        JR NZ, FSF_LP              ; 12 T -> 32 T total (>= 29 T TMS9918A spec!)
        DEC D
        JR NZ, FSF_LP
        EI
        RET

; Fast 17-byte Sprite Attribute Table blit to VRAM 0x1B00
FLUSH_SAT_FAST:
        DI
        LD A, 0x00                 ; VRAM_SAT lo (0x1B00)
        OUT (0x99), A
        LD A, 0x5B                 ; VRAM_SAT hi | 0x40 (0x1B | 0x40 = 0x5B)
        OUT (0x99), A
        LD HL, SAT_BUF
        LD C, 0x98
        LD B, 17
FSAF_LP:
        OUTI
        NOP
        JR NZ, FSAF_LP
        EI
        RET

DRAW_STR:
        LD A, (HL)
        OR A
        RET Z
        LD (DE), A
        INC HL
        INC DE
        JR DRAW_STR

; ============================================================================
; GLOBAL KEYS (M = MUTE, P/ESC = PAUSE)
; ============================================================================
CHECK_GLOBAL_KEYS:
        LD A, 4
        CALL SNSMAT
        BIT 2, A
        JR NZ, CGK_NO_M
        LD A, (PREV_KEYS)
        BIT 1, A
        RET NZ
        SET 1, A
        LD (PREV_KEYS), A
        LD A, (MUTE_FLAG)
        XOR 1
        LD (MUTE_FLAG), A
        OR A
        JR Z, CGK_UNM
        CALL SILENCE_PSG
CGK_UNM:
        LD A, 1
        LD (HUD_DIRTY), A
        RET
CGK_NO_M:
        LD A, (PREV_KEYS)
        RES 1, A
        LD (PREV_KEYS), A
        RET

CHECK_PAUSE_KEY:
        XOR A
        LD (TMP_B), A
        LD A, 4
        CALL SNSMAT
        BIT 5, A                   ; 'P'
        JR NZ, CPK_ESC
        LD A, 1
        LD (TMP_B), A
CPK_ESC:
        LD A, 7
        CALL SNSMAT
        BIT 2, A                   ; 'ESC'
        JR NZ, CPK_EVAL
        LD A, 1
        LD (TMP_B), A
CPK_EVAL:
        LD A, (TMP_B)
        OR A
        JR Z, CPK_REL
        LD A, (PREV_KEYS)
        BIT 0, A
        JR NZ, CPK_NONE
        SET 0, A
        LD (PREV_KEYS), A
        LD A, 1
        RET
CPK_REL:
        LD A, (PREV_KEYS)
        RES 0, A
        LD (PREV_KEYS), A
CPK_NONE:
        XOR A
        RET

; ============================================================================
; PSG AUDIO ENGINE (Ch A & B = Driving BGM, Ch C = Priority SFX)
; ============================================================================
SILENCE_PSG:
        LD A, 8
        LD E, 0
        CALL WRTPSG
        LD A, 9
        LD E, 0
        CALL WRTPSG
        LD A, 10
        LD E, 0
        CALL WRTPSG
        XOR A
        LD (SFX_ID), A
        LD (SFX_TMR), A
        RET

PLAY_SFX:
        LD B, A
        LD A, (MUTE_FLAG)
        OR A
        RET NZ
        LD A, B
        LD (SFX_ID), A
        LD A, 14
        LD (SFX_TMR), A
        RET

UPDATE_AUDIO:
        LD A, (MUTE_FLAG)
        OR A
        RET NZ
        CALL UPDATE_BGM
        CALL UPDATE_SFX
        RET

UPDATE_BGM:
        LD A, (BGM_TMR)
        OR A
        JR Z, UBGM_NEXT
        DEC A
        LD (BGM_TMR), A
        RET
UBGM_NEXT:
        LD A, (SPD_LV)
        LD B, A
        LD A, 11
        SUB B
        CP 4
        JR NC, UBGM_T_OK
        LD A, 4
UBGM_T_OK:
        LD (BGM_TMR), A

        LD A, (BGM_STEP)
        LD C, A
        INC A
        AND 0x0F
        LD (BGM_STEP), A

        ; Channel A: Bassline
        PUSH BC
        LD HL, BGM_BASS_TBL
        LD E, C
        LD D, 0
        ADD HL, DE
        ADD HL, DE
        LD E, (HL)
        PUSH HL
        LD A, 0
        CALL WRTPSG
        POP HL
        INC HL
        LD E, (HL)
        LD A, 1
        CALL WRTPSG
        LD A, 8
        LD E, 8
        CALL WRTPSG
        POP BC

        ; Channel B: Arp pulse
        LD HL, BGM_LEAD_TBL
        LD E, C
        LD D, 0
        ADD HL, DE
        ADD HL, DE
        LD E, (HL)
        PUSH HL
        LD A, 2
        CALL WRTPSG
        POP HL
        INC HL
        LD E, (HL)
        LD A, 3
        CALL WRTPSG
        LD A, 9
        LD E, 6
        CALL WRTPSG

        ; Mixer: Tone A,B,C on (0xB8 preserves MSX joystick I/O!)
        LD A, 7
        LD E, 0xB8
        CALL WRTPSG
        RET

UPDATE_SFX:
        LD A, (SFX_TMR)
        OR A
        JP Z, USFX_OFF
        DEC A
        LD (SFX_TMR), A
        LD B, A

        LD A, (SFX_ID)
        CP 2
        JR Z, SFX_JUMP
        CP 3
        JR Z, SFX_DASH
        CP 4
        JR Z, SFX_ITEM
        CP 5
        JR Z, SFX_SPD
        CP 6
        JR Z, SFX_OVER
        CP 7
        JR Z, SFX_HITL
        CP 8
        JR Z, SFX_HITR
        LD E, 0x90
        LD D, 0x00
        JR USFX_OUT

SFX_JUMP:
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, 0x40
        LD E, A
        LD D, 0x00
        JR USFX_OUT

SFX_DASH:
        LD A, 16
        SUB B
        ADD A, A
        ADD A, 0x30
        LD E, A
        LD D, 0x00
        JR USFX_OUT

SFX_ITEM:
        LD A, B
        CP 7
        JR C, SFX_I2
        LD E, 0x70
        LD D, 0x00
        JR USFX_OUT
SFX_I2: LD E, 0x54
        LD D, 0x00
        JR USFX_OUT

SFX_SPD:
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, 0x35
        LD E, A
        LD D, 0x00
        JR USFX_OUT

SFX_OVER:
        LD A, 16
        SUB B
        ADD A, A
        ADD A, A
        ADD A, 0x80
        LD E, A
        LD D, 0x02
        JR USFX_OUT

SFX_HITL:
        LD E, 0xC0
        LD D, 0x03
        JR USFX_OUT

SFX_HITR:
        LD E, 0x40
        LD D, 0x02

USFX_OUT:
        PUSH DE
        LD A, 4
        CALL WRTPSG
        POP DE
        LD A, 5
        LD E, D
        CALL WRTPSG
        LD A, 10
        LD E, 12
        CALL WRTPSG
        RET

USFX_OFF:
        LD A, 10
        LD E, 0
        CALL WRTPSG
        RET

; ============================================================================
; UTILITIES: VBLANK WAIT & 16-BIT LFSR RNG
; ============================================================================
WAIT_VBLANK:
        EI
        LD A, (JIFFY)
WVB_LP: LD B, A
        LD A, (JIFFY)
        CP B
        JR Z, WVB_LP
        RET

NEXT_RNG:
        LD HL, (RNG_SEED)
        LD A, H
        RRA
        LD A, L
        RRA
        XOR H
        LD H, A
        LD A, L
        RRA
        LD A, H
        RRA
        XOR L
        LD L, A
        XOR H
        LD H, A
        LD (RNG_SEED), HL
        RET

; ============================================================================
; LOOKUP TABLES & STRINGS
; ============================================================================
JUMP_Y_TBL:
        DB 0, 3, 6, 8, 10, 12, 13, 14, 15, 16, 16, 16, 16, 16
        DB 16, 15, 14, 13, 12, 10, 8, 6, 4, 3, 2, 1, 0

; Quarter-pixels per 60Hz frame (32 = 8px/frame = 480 px/sec = 60 rows/sec!)
; LV1=45px/s, LV2=60, LV3=90, LV4=120, LV5=180, LV6=240, LV7=360, LV8=480px/s!
SPEED_STEP_TBL:
        DB 3, 4, 6, 8, 12, 16, 24, 32

; Wave spacing (rows between obstacle waves) scaled proportionally to speed!
WAVE_GAP_TBL:
        DB 6, 6, 7, 8, 9, 11, 13, 16

BGM_BASS_TBL:
        DW 0x01AC, 0x01AC, 0x0154, 0x01AC
        DW 0x017D, 0x017D, 0x0154, 0x017D
        DW 0x01E0, 0x01E0, 0x017D, 0x01E0
        DW 0x0154, 0x0154, 0x012F, 0x0154

BGM_LEAD_TBL:
        DW 0x00D6, 0x00AA, 0x008F, 0x00AA
        DW 0x00BE, 0x0097, 0x007F, 0x0097
        DW 0x00F0, 0x00BE, 0x00A0, 0x00BE
        DW 0x00AA, 0x008F, 0x0071, 0x008F

; Strings
STR_TITLE_TOP:     DB "MSX1 60FPS SPLIT RUN", 0
STR_TITLE_NAME:    DB "R U N U P", 0
STR_TITLE_SUB:     DB "2PX SMOOTH PHASE RUNNER", 0
STR_SEL_MODE:      DB "-- U/D:MODE L/R:LV --", 0
STR_MODE_NORM_ON:  DB "> NORMAL  (SAME)  <", 0
STR_MODE_NORM_OFF: DB "  NORMAL  (SAME)   ", 0
STR_MODE_MIRR_ON:  DB "> MIRROR  (FLIP)  <", 0
STR_MODE_MIRR_OFF: DB "  MIRROR  (FLIP)   ", 0
STR_START_SPD:     DB "START SPD : < LV 1 >", 0
STR_CTRL1:         DB "L/R   : STEER  X2:DASH", 0
STR_CTRL2:         DB "BTN A : JUMP   P:PAUSE", 0
STR_CTRL3:         DB "HP DIFF 10% = 1PT LAG", 0
STR_PRESS_START:   DB "PRESS SPACE / BTN A", 0
STR_PRESS_BLANK:   DB "                   ", 0

STR_HUD_DIST:      DB "DIST", 0
STR_HUD_SPD:       DB "SPD ", 0
STR_HUD_LV:        DB "LV ", 0
STR_HUD_UP:        DB "UP!!", 0
STR_HUD_MODE:      DB "MODE", 0
STR_HUD_NORM:      DB "NORM", 0
STR_HUD_MIRR:      DB "MIRR", 0
STR_HUD_LAG:       DB "LAG ", 0
STR_HUD_SYNC0:     DB "SYNC 0", 0
STR_HUD_MAIN:      DB "MAIN", 0
STR_HUD_ECHO:      DB "ECHO", 0
STR_HUD_HI:        DB "HI", 0
STR_SND_ON:        DB "SND ", 0
STR_SND_OFF:       DB "MUTE", 0
STR_PAUSED:        DB "PAUSED", 0

STR_GAMEOVER_BOX:  DB "**********", 0
STR_GAMEOVER:      DB " GAMEOVER ", 0
STR_MAIN_DOWN:     DB " MAIN  0% ", 0
STR_ECHO_DOWN:     DB " ECHO  0% ", 0
STR_RETRY:         DB " BTN A:GO ", 0

; ============================================================================
; GRAPHICS DATA (GENERATED BY tools/gfx_data.py)
; ============================================================================
DATA_TILES_PAT:
        INCBIN "build/assets/tiles_pat.bin"
DATA_TILES_CLR:
        INCBIN "build/assets/tiles_clr.bin"
DATA_SPRITES:
        INCBIN "build/assets/sprites.bin"
