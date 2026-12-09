; =============================================================================
; NOVA: RAILSWITCH - MSX1 SCREEN 2 (32KB Flat ROM, C-BIOS Compatible)
; =============================================================================
        ORG $4000

; Standard MSX Cartridge Header
        DB "AB"
        DW ENTRY_POINT
        DW $0000
        DW $0000
        DW $0000
        DS 6, 0

; -----------------------------------------------------------------------------
; MSX1 BIOS Entry Points (100% C-BIOS Compatible)
; -----------------------------------------------------------------------------
DISSCR  EQU $0041
ENASCR  EQU $0044
WRTVDP  EQU $0047
WRTVRM  EQU $004D
FILVRM  EQU $0056
LDIRVM  EQU $005C
CHGMOD  EQU $005F
GICINI  EQU $0090
WRTPSG  EQU $0093
GTSTCK  EQU $00D5
GTTRIG  EQU $00D8
SNSMAT  EQU $0141
JIFFY   EQU $FC9E

; -----------------------------------------------------------------------------
; VRAM Addresses (SCREEN 2)
; -----------------------------------------------------------------------------
VRAM_PGT0 EQU $0000
VRAM_PGT1 EQU $0800
VRAM_PGT2 EQU $1000
VRAM_PNT  EQU $1800
VRAM_SAT  EQU $1B00
VRAM_CT0  EQU $2000
VRAM_CT1  EQU $2800
VRAM_CT2  EQU $3000
VRAM_SPT  EQU $3800

; -----------------------------------------------------------------------------
; RAM Map ($C000 - $C3FF)
; -----------------------------------------------------------------------------
CUR_GRID      EQU $C000     ; 160 bytes (16x10)
CUR_SWITCHES  EQU $C0A0     ; 48 bytes (8 x 6B: x,y,trunk,b0,b1,state)
CUR_SPAWNS    EQU $C0D0     ; 24 bytes (6 x 4B: x,y,dir,color)
CUR_STN_CNT   EQU $C0E8     ; 1 byte (2..4 stations on map)
CUR_STATIONS  EQU $C0E9     ; 12 bytes (4 x 3B: gx, gy, color)

TRAINS        EQU $C100     ; 6 x 16B = 96 bytes
TRAIN_SIZE    EQU 16
MAX_TRAINS    EQU 6
; Train struct offsets:
TR_ACTIVE     EQU 0         ; 0=off, 1=moving, 2=held
TR_GX         EQU 1         ; 0..15
TR_GY         EQU 2         ; 0..9
TR_DIR        EQU 3         ; 0=N,1=E,2=S,3=W
TR_SUB        EQU 4         ; 0..15 sub-pixel offset in cell
TR_COL        EQU 5         ; 0=R,1=C,2=Y,3=G
TR_PX         EQU 6         ; screen X
TR_PY         EQU 7         ; screen Y
TR_ACC        EQU 8         ; fractional speed accumulator
TR_HOLD       EQU 9         ; frames held
TR_SCORED     EQU 10        ; 1 if scored on current cell
TR_TYPE       EQU 11        ; 0=LOCAL(1.0x), 1=EXPRESS(1.5x), 2=CARGO(0.75x)
TR_NM_CD      EQU 12        ; near-miss cooldown frames

SAT_BUF       EQU $C180     ; 128 bytes SAT shadow

GAME_STATE    EQU $C200     ; 0=Title, 1=Play, 2=Pause, 3=Crash, 4=GameOver
SELECTED_MAP  EQU $C201     ; 0..2
CURSOR_SW     EQU $C202     ; 0..7
FRAME_CNT     EQU $C203
TICK_60       EQU $C204
TIME_SEC      EQU $C205
TIME_MIN      EQU $C206
SCORE_LO      EQU $C207
SCORE_HI      EQU $C208
HISCORE_TBL   EQU $C209     ; 3 x 2B = 6 bytes ($C209..$C20E)
LEVEL         EQU $C20F
STATIONS_HIT  EQU $C210
ACTIVE_TRAINS EQU $C211
TRAIN_SPEED   EQU $C212
HOLD_SW       EQU $C213     ; $FF=none, 0..7=held switch
HOLD_TIMER    EQU $C214
HOLD_COOLDOWN EQU $C215
SPAWN_TIMER   EQU $C216
SPAWN_WARN_ID EQU $C217     ; $FF=none, 0..5=spawn index
SPAWN_WARN_TM EQU $C218
CRASH_X       EQU $C219
CRASH_Y       EQU $C21A
CRASH_TIMER   EQU $C21B
HUD_DIRTY     EQU $C21C
TITLE_TX      EQU $C21D     ; animated train X on title screen

PREV_STICK    EQU $C220
PREV_TRIG_A   EQU $C221
PREV_TRIG_B   EQU $C222
PREV_ROW0     EQU $C223
PREV_ROW1     EQU $C224
PREV_ROW4     EQU $C225
PREV_ROW7     EQU $C226
PREV_ROW8     EQU $C227

BGM_MUTE      EQU $C230
BGM_POS       EQU $C231
BGM_TIMER     EQU $C232
SFX_ID        EQU $C233
SFX_TIMER     EQU $C234
BONUS_FLASH   EQU $C235     ; brief flash timer for station bonus
GAME_MODE     EQU $C236     ; 0=ENDLESS, 1=SHIFT 90S
COMBO         EQU $C237     ; 1..5 station request combo
MAX_COMBO     EQU $C238     ; best combo in run
REQ_STN_IDX   EQU $C239     ; active requested station index
REQ_TIMER     EQU $C23A     ; seconds remaining for request
CLOSE_CALLS   EQU $C23B     ; total near-miss count
TOAST_ID      EQU $C23C     ; 0=none, 1=COMBO, 2=CLOSE CALL
TOAST_TIMER   EQU $C23D     ; frames remaining for bottom toast
SHIFT_CLEAR   EQU $C23E     ; 0=Crash, 1=Shift Complete

TMP_A         EQU $C240
TMP_B         EQU $C241
TMP_C         EQU $C242
TMP_D         EQU $C243
TMP_PTR       EQU $C244     ; 2 bytes

; =============================================================================
; Entry Point
; =============================================================================
ENTRY_POINT:
        DI
        LD SP, $F380
        EI

        ; Clear game RAM ($C000..$C2FF)
        LD HL, $C000
        LD DE, $C001
        LD BC, $02FF
        LD (HL), 0
        LDIR

        CALL GICINI
        CALL INIT_VIDEO
        CALL INIT_SOUND

        XOR A
        LD (SELECTED_MAP), A
        CALL ENTER_TITLE

; -----------------------------------------------------------------------------
; Main 60Hz Loop
; -----------------------------------------------------------------------------
MAIN_LOOP:
        CALL WAIT_VBLANK
        LD HL, FRAME_CNT
        INC (HL)

        CALL UPDATE_SOUND
        CALL READ_INPUT_STATE

        LD A, (GAME_STATE)
        OR A
        JR Z, .st_title
        CP 1
        JR Z, .st_play
        CP 2
        JR Z, .st_pause
        CP 3
        JR Z, .st_crash
        JR .st_gameover

.st_title:
        CALL UPDATE_TITLE
        JR MAIN_LOOP

.st_play:
        CALL UPDATE_PLAY
        JR MAIN_LOOP

.st_pause:
        CALL UPDATE_PAUSE
        JR MAIN_LOOP

.st_crash:
        CALL UPDATE_CRASH
        JR MAIN_LOOP

.st_gameover:
        CALL UPDATE_GAMEOVER
        JR MAIN_LOOP

; -----------------------------------------------------------------------------
; Wait for VBlank using BIOS JIFFY counter
; -----------------------------------------------------------------------------
WAIT_VBLANK:
        LD A, (JIFFY)
        LD B, A
.wv_loop:
        HALT
        LD A, (JIFFY)
        CP B
        JR Z, .wv_loop
        RET

; -----------------------------------------------------------------------------
; State Transitions & Handlers
; -----------------------------------------------------------------------------
ENTER_TITLE:
        XOR A
        LD (GAME_STATE), A
        LD (TITLE_TX), A
        CALL STOP_BGM
        CALL DRAW_TITLE_SCREEN
        RET

UPDATE_TITLE:
        ; Animate demo train sprite across title track (row 7 = Y=56)
        LD A, (TITLE_TX)
        ADD A, 2
        LD (TITLE_TX), A
        CALL CLEAR_SAT_BUF
        ; Sprite 0: demo train moving East
        LD HL, SAT_BUF
        LD (HL), 51             ; Y
        INC HL
        LD A, (TITLE_TX)
        LD (HL), A              ; X
        INC HL
        LD (HL), 4              ; Pattern 4 (Train East)
        INC HL
        LD (HL), 11             ; Light Yellow
        CALL FLUSH_SAT

        ; Map selection Up/Down, Mode toggle Left/Right
        CALL CHECK_STICK_EDGE
        CP 1                    ; Up
        JR Z, .map_up
        CP 5                    ; Down
        JR Z, .map_dn
        CP 3                    ; Right
        JR Z, .toggle_mode
        CP 7                    ; Left
        JR Z, .toggle_mode
        JR .chk_start

.toggle_mode:
        LD A, (GAME_MODE)
        XOR 1
        LD (GAME_MODE), A
        LD A, 1
        CALL PLAY_SFX
        CALL DRAW_TITLE_MAP_CURSOR
        RET

.map_up:
        LD A, (SELECTED_MAP)
        OR A
        JR Z, .wrap_up
        DEC A
        JR .set_map
.wrap_up:
        LD A, 2
.set_map:
        LD (SELECTED_MAP), A
        LD A, 1                 ; Switch clack SFX
        CALL PLAY_SFX
        CALL DRAW_TITLE_MAP_CURSOR
        RET

.map_dn:
        LD A, (SELECTED_MAP)
        INC A
        CP 3
        JR C, .set_map
        XOR A
        JR .set_map

.chk_start:
        ; Space / Button A / Enter starts game
        CALL CHECK_TRIG_A_EDGE
        OR A
        JR NZ, .start_now
        CALL CHECK_ENTER_EDGE
        OR A
        RET Z
.start_now:
        LD A, 3                 ; Whistle SFX
        CALL PLAY_SFX
        CALL START_NEW_GAME
        RET

UPDATE_PAUSE:
        CALL CHECK_PAUSE_EDGE
        OR A
        RET Z
        LD A, 1
        LD (GAME_STATE), A
        CALL DRAW_BOTTOM_BAR
        RET

UPDATE_CRASH:
        LD HL, CRASH_TIMER
        DEC (HL)
        JR Z, .to_gameover
        CALL RENDER_SPRITES
        RET
.to_gameover:
        LD A, 4
        LD (GAME_STATE), A
        CALL CHECK_UPDATE_HISCORE
        CALL DRAW_GAMEOVER_OVERLAY
        RET

UPDATE_GAMEOVER:
        CALL CHECK_TRIG_A_EDGE
        OR A
        JR NZ, .restart
        CALL CHECK_ENTER_EDGE
        OR A
        JR NZ, .restart
        CALL CHECK_PAUSE_EDGE
        OR A
        RET Z
        CALL ENTER_TITLE
        RET
.restart:
        LD A, 3
        CALL PLAY_SFX
        CALL START_NEW_GAME
        RET

; -----------------------------------------------------------------------------
; Include Modules
; -----------------------------------------------------------------------------
        INCLUDE "video.asm"
        INCLUDE "input.asm"
        INCLUDE "game.asm"
        INCLUDE "sound.asm"
        INCLUDE "data.asm"
