; =============================================================================
; video.asm - TMS9918A SCREEN 2 Rendering, HUD, Map, Switches, and Sprites
; =============================================================================

INIT_VIDEO:
        CALL DISSCR
        LD A, 2
        CALL CHGMOD             ; SCREEN 2

        ; VDP R1 = $E2 (16K, Screen ON, IE ON, 16x16 sprites)
        LD B, $E2
        LD C, 1
        CALL WRTVDP
        ; VDP R7 = $01 (Black border/backdrop)
        LD B, $01
        LD C, 7
        CALL WRTVDP

        ; Upload identical tile patterns & colors to all 3 SCREEN 2 banks
        LD HL, TILE_PATTERNS
        LD DE, VRAM_PGT0
        LD BC, 2048
        CALL LDIRVM
        LD HL, TILE_PATTERNS
        LD DE, VRAM_PGT1
        LD BC, 2048
        CALL LDIRVM
        LD HL, TILE_PATTERNS
        LD DE, VRAM_PGT2
        LD BC, 2048
        CALL LDIRVM

        LD HL, TILE_COLORS
        LD DE, VRAM_CT0
        LD BC, 2048
        CALL LDIRVM
        LD HL, TILE_COLORS
        LD DE, VRAM_CT1
        LD BC, 2048
        CALL LDIRVM
        LD HL, TILE_COLORS
        LD DE, VRAM_CT2
        LD BC, 2048
        CALL LDIRVM

        ; Upload 16x16 sprite patterns (9 sprites x 32B = 288B)
        LD HL, SPRITE_PATTERNS
        LD DE, VRAM_SPT
        LD BC, 288
        CALL LDIRVM

        CALL CLEAR_SCREEN
        CALL CLEAR_SAT_BUF
        CALL FLUSH_SAT
        CALL ENASCR
        RET

CLEAR_SCREEN:
        LD HL, VRAM_PNT
        LD BC, 768
        XOR A                   ; Tile 0 = space
        CALL FILVRM
        RET

; Print null-terminated ASCII string at (B=col 0..31, C=row 0..23), HL=str
PRINT_STR:
        PUSH HL
        CALL CALC_PNT_ADDR      ; HL = VRAM_PNT + row*32 + col
        EX DE, HL               ; DE = VRAM addr
        POP HL                  ; HL = string ptr
.ps_loop:
        LD A, (HL)
        OR A
        RET Z
        SUB 32                  ; ASCII 32..95 -> tile 0..63
        PUSH HL
        PUSH DE
        EX DE, HL
        CALL WRTVRM
        POP DE
        POP HL
        INC HL
        INC DE
        JR .ps_loop

; Calculate PNT address: B=col, C=row -> HL = VRAM_PNT + C*32 + B
CALC_PNT_ADDR:
        LD L, C
        LD H, 0
        ADD HL, HL              ; *2
        ADD HL, HL              ; *4
        ADD HL, HL              ; *8
        ADD HL, HL              ; *16
        ADD HL, HL              ; *32
        LD A, B
        ADD A, L
        LD L, A
        JR NC, .cpa_nc
        INC H
.cpa_nc:
        LD DE, VRAM_PNT
        ADD HL, DE
        RET

; Put single tile A at col B, row C
PUT_TILE:
        PUSH AF
        CALL CALC_PNT_ADDR
        POP AF
        CALL WRTVRM
        RET

; Put 2x2 tile block starting at base tile A at logical cell (D=gx 0..15, E=gy 0..9)
; Screen col = D*2, Screen row = E*2 + 2
PUT_CELL_2X2:
        PUSH AF
        LD A, D
        ADD A, A
        LD B, A
        LD A, E
        ADD A, A
        ADD A, 2
        LD C, A
        CALL CALC_PNT_ADDR      ; HL = TL VRAM addr
        POP AF
        ; TL
        PUSH AF
        CALL WRTVRM
        ; TR
        INC HL
        POP AF
        INC A
        PUSH AF
        CALL WRTVRM
        ; BL (+31)
        LD DE, 31
        ADD HL, DE
        POP AF
        INC A
        PUSH AF
        CALL WRTVRM
        ; BR
        INC HL
        POP AF
        INC A
        CALL WRTVRM
        RET

; =============================================================================
; Title Screen
; =============================================================================
DRAW_TITLE_SCREEN:
        CALL DISSCR
        CALL CLEAR_SCREEN

        ; Top decorative track bar on row 7
        LD HL, VRAM_PNT + (7 * 32)
        LD BC, 32
        LD A, 162               ; Title yellow track tile
        CALL FILVRM

        ; Bottom divider on row 19
        LD HL, VRAM_PNT + (19 * 32)
        LD BC, 32
        LD A, 160
        CALL FILVRM

        LD B, 7
        LD C, 3
        LD HL, STR_TITLE_1
        CALL PRINT_STR

        LD B, 4
        LD C, 5
        LD HL, STR_TITLE_2
        CALL PRINT_STR

        LD B, 6
        LD C, 10
        LD HL, STR_SEL_MAP
        CALL PRINT_STR

        LD B, 9
        LD C, 12
        LD HL, STR_MAP_1
        CALL PRINT_STR

        LD B, 9
        LD C, 14
        LD HL, STR_MAP_2
        CALL PRINT_STR

        LD B, 9
        LD C, 16
        LD HL, STR_MAP_3
        CALL PRINT_STR

        LD B, 3
        LD C, 20
        LD HL, STR_CTRL_1
        CALL PRINT_STR

        LD B, 3
        LD C, 21
        LD HL, STR_CTRL_2
        CALL PRINT_STR

        LD B, 5
        LD C, 23
        LD HL, STR_PRESS_START
        CALL PRINT_STR

        CALL DRAW_TITLE_MAP_CURSOR
        CALL ENASCR
        RET

DRAW_TITLE_MAP_CURSOR:
        ; Clear old markers at col 7, rows 12,14,16
        LD A, 0
        LD B, 7
        LD C, 12
        CALL PUT_TILE
        LD A, 0
        LD B, 7
        LD C, 14
        CALL PUT_TILE
        LD A, 0
        LD B, 7
        LD C, 16
        CALL PUT_TILE

        LD A, (SELECTED_MAP)
        ADD A, A
        ADD A, 12
        LD C, A
        LD B, 7
        LD A, 163               ; Yellow '>'
        CALL PUT_TILE

        ; Show Mode & High Score on row 18
        LD B, 1
        LD C, 18
        LD A, (GAME_MODE)
        OR A
        JR NZ, .tm_shift
        LD HL, STR_MODE_END
        JR .tm_pr
.tm_shift:
        LD HL, STR_MODE_SHF
.tm_pr:
        CALL PRINT_STR

        LD B, 16
        LD C, 18
        LD HL, STR_HI_LABEL
        CALL PRINT_STR

        LD A, (SELECTED_MAP)
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, HISCORE_TBL
        ADD HL, DE
        LD E, (HL)
        INC HL
        LD D, (HL)              ; DE = hiscore
        LD B, 19
        LD C, 18
        CALL PRINT_NUM5_X10
        RET

; =============================================================================
; Full Playfield & Map Drawing
; =============================================================================
DRAW_PLAYFIELD:
        CALL DISSCR
        CALL CLEAR_SCREEN

        ; Draw all 16x10 cells
        LD E, 0                 ; gy = 0..9
.dp_row:
        LD D, 0                 ; gx = 0..15
.dp_col:
        PUSH DE
        CALL DRAW_CELL_AT
        POP DE
        INC D
        LD A, D
        CP 16
        JR C, .dp_col
        INC E
        LD A, E
        CP 10
        JR C, .dp_row

        ; Draw bottom divider & controls bar (rows 22..23)
        LD HL, VRAM_PNT + (22 * 32)
        LD BC, 32
        LD A, 160
        CALL FILVRM

        CALL DRAW_BOTTOM_BAR
        CALL DRAW_HUD_STATIC
        CALL UPDATE_HUD
        CALL ENASCR
        RET

DRAW_BOTTOM_BAR:
        LD B, 0
        LD C, 23
        LD HL, STR_BOT_BAR
        CALL PRINT_STR
        RET

DRAW_HUD_STATIC:
        LD B, 0
        LD C, 0
        LD HL, STR_HUD_ROW0
        CALL PRINT_STR
        LD B, 0
        LD C, 1
        LD HL, STR_HUD_ROW1
        CALL PRINT_STR
        ; Print Map number (1..3) at col 30, row 0
        LD A, (SELECTED_MAP)
        ADD A, '1' - 32
        LD B, 30
        LD C, 0
        CALL PUT_TILE
        RET

; Update dynamic HUD numbers (Score, Time, Level, Trains, Stations, Signal)
UPDATE_HUD:
        ; Score (col 6, row 0) -> 6 digits (SCORE * 10)
        LD DE, (SCORE_LO)
        LD B, 6
        LD C, 0
        CALL PRINT_NUM5_X10

        ; Time MM:SS (col 19, row 0)
        LD A, (TIME_MIN)
        LD B, 19
        LD C, 0
        CALL PRINT_DEC2
        LD A, (TIME_SEC)
        LD B, 22
        LD C, 0
        CALL PRINT_DEC2

        ; Level (col 3, row 1)
        LD A, (LEVEL)
        ADD A, '0' - 32
        LD B, 3
        LD C, 1
        CALL PUT_TILE

        ; Active Trains (col 10, row 1)
        LD A, (ACTIVE_TRAINS)
        ADD A, '0' - 32
        LD B, 10
        LD C, 1
        CALL PUT_TILE

        ; Combo multiplier x1..x5 (col 18, row 1)
        LD A, (COMBO)
        ADD A, '0' - 32
        LD B, 18
        LD C, 1
        CALL PUT_TILE

        ; Signal status (col 24, row 1): RDY / HLD / CLD
        LD A, (HOLD_SW)
        CP $FF
        JR NZ, .sig_hld
        LD A, (HOLD_COOLDOWN)
        OR A
        JR NZ, .sig_cld
        LD HL, STR_SIG_RDY
        JR .sig_pr
.sig_hld:
        LD HL, STR_SIG_HLD
        JR .sig_pr
.sig_cld:
        LD HL, STR_SIG_CLD
.sig_pr:
        LD B, 24
        LD C, 1
        CALL PRINT_STR

        XOR A
        LD (HUD_DIRTY), A
        RET

; Draw logical cell at (D=gx, E=gy)
DRAW_CELL_AT:
        ; Offset = gy*16 + gx
        LD A, E
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, D
        LD L, A
        LD H, 0
        LD BC, CUR_GRID
        ADD HL, BC
        LD A, (HL)

        ; Switch?
        BIT 7, A
        JR NZ, .draw_sw
        ; Station?
        BIT 6, A
        JR NZ, .draw_stn
        ; Empty?
        OR A
        JR NZ, .draw_fixed
        ; Subtle empty cell (72..75)
        LD A, 72
        JP PUT_CELL_2X2

.draw_fixed:
        ; 1..7 -> base tile = 76 + (A-1)*4
        DEC A
        ADD A, A
        ADD A, A
        ADD A, 76
        JP PUT_CELL_2X2

.draw_stn:
        ; 0x40 | (color<<1) | orient -> base tile = 128 + (A & 7)*4
        AND 7
        ADD A, A
        ADD A, A
        ADD A, 128
        JP PUT_CELL_2X2

.draw_sw:
        AND 7
        JP DRAW_SWITCH_BY_ID

; Draw switch id A (0..7) with active route & numbered badge
DRAW_SWITCH_BY_ID:
        LD (TMP_A), A           ; save switch_id
        ; Entry = CUR_SWITCHES + id*6
        LD L, A
        LD H, 0
        ADD HL, HL              ; *2
        LD B, H
        LD C, L
        ADD HL, HL              ; *4
        ADD HL, BC              ; *6
        LD BC, CUR_SWITCHES
        ADD HL, BC

        LD D, (HL)              ; gx
        INC HL
        LD E, (HL)              ; gy
        INC HL
        LD B, (HL)              ; trunk_dir
        INC HL
        LD C, (HL)              ; b0
        INC HL
        LD A, (HL)              ; b1
        INC HL
        PUSH AF
        LD A, (HL)              ; state (0 or 1)
        OR A
        JR Z, .use_b0
        POP AF                  ; A = b1
        JR .got_branch
.use_b0:
        POP AF
        LD A, C                 ; A = b0
.got_branch:
        ; Combine trunk B and active branch A -> index = (B<<2) | A
        LD C, A
        LD A, B
        ADD A, A
        ADD A, A
        OR C
        LD HL, PAIR_TO_ACTIVE_TILE
        LD C, A
        LD B, 0
        ADD HL, BC
        LD A, (HL)              ; base active tile (104..124)

        PUSH DE
        CALL PUT_CELL_2X2       ; Draw glowing green active path
        POP DE

        ; Overlay switch number badge in Top-Left corner of cell (gx*2, gy*2+2)
        LD A, D
        ADD A, A
        LD B, A
        LD A, E
        ADD A, A
        ADD A, 2
        LD C, A
        LD A, (TMP_A)           ; switch id 0..7
        LD HL, HOLD_SW
        CP (HL)
        JR Z, .badge_red
        ADD A, 64               ; Yellow badge 1..8
        JR .put_badge
.badge_red:
        ADD A, 164              ; Red signal badge 1..8
.put_badge:
        CALL PUT_TILE
        RET

; Lookup table: (dir1<<2)|dir2 -> active track base tile (104..124)
; N=0, E=1, S=2, W=3
PAIR_TO_ACTIVE_TILE:
        DB 108, 112, 108, 116   ; N+N, N+E(NE), N+S(V), N+W(NW)
        DB 112, 104, 120, 104   ; E+N(NE), E+E, E+S(SE), E+W(H)
        DB 108, 120, 108, 124   ; S+N(V), S+E(SE), S+S, S+W(SW)
        DB 116, 104, 124, 104   ; W+N(NW), W+E(H), W+S(SW), W+W

; =============================================================================
; Number Printing Helpers
; =============================================================================
; Print 2-digit decimal A (0..99) at col B, row C
PRINT_DEC2:
        PUSH BC
        LD D, 0
.pd2_div:
        CP 10
        JR C, .pd2_done
        SUB 10
        INC D
        JR .pd2_div
.pd2_done:
        LD E, A                 ; E = ones, D = tens
        POP BC
        PUSH BC
        PUSH DE
        LD A, D
        ADD A, '0' - 32
        CALL PUT_TILE
        POP DE
        POP BC
        INC B
        LD A, E
        ADD A, '0' - 32
        CALL PUT_TILE
        RET

; Print 16-bit DE as 5 digits + trailing '0' (6 chars) at col B, row C
PRINT_NUM5_X10:
        PUSH BC
        EX DE, HL               ; HL = value
        LD IX, POW10_TBL
        LD B, 5
.pn5_loop:
        PUSH BC
        LD E, (IX+0)
        LD D, (IX+1)
        INC IX
        INC IX
        LD C, 0
.pn5_sub:
        OR A
        SBC HL, DE
        JR C, .pn5_addback
        INC C
        JR .pn5_sub
.pn5_addback:
        ADD HL, DE
        LD A, C
        ADD A, '0' - 32
        ; Write digit to current col/row on stack
        POP BC                  ; B = remaining count
        EX (SP), HL             ; HL = (B_col << 8) | C_row
        PUSH BC
        PUSH HL
        LD B, H
        LD C, L
        CALL PUT_TILE
        POP HL
        INC H                   ; col++
        POP BC
        EX (SP), HL             ; restore value in HL, updated col/row on stack
        DJNZ .pn5_loop

        ; Trailing '0'
        POP BC                  ; B = col, C = row
        LD A, '0' - 32
        CALL PUT_TILE
        RET

POW10_TBL:
        DW 10000, 1000, 100, 10, 1

; =============================================================================
; Sprite Management (Shadow SAT -> VRAM_SAT)
; =============================================================================
CLEAR_SAT_BUF:
        LD HL, SAT_BUF
        LD B, 32
.csb_loop:
        LD (HL), 208            ; Y=208 hides sprite (and terminates list!)
        INC HL
        LD (HL), 0
        INC HL
        LD (HL), 0
        INC HL
        LD (HL), 0
        INC HL
        DJNZ .csb_loop
        RET

FLUSH_SAT:
        LD HL, SAT_BUF
        LD DE, VRAM_SAT
        LD BC, 128
        CALL LDIRVM
        RET

; Build SAT_BUF for active gameplay / crash state
RENDER_SPRITES:
        CALL CLEAR_SAT_BUF
        LD DE, SAT_BUF

        ; 1. Crash Explosion Sprite (if in Crash state)
        LD A, (GAME_STATE)
        CP 3
        JR NZ, .rs_cursor
        LD A, (CRASH_Y)
        DEC A
        LD (DE), A
        INC DE
        LD A, (CRASH_X)
        LD (DE), A
        INC DE
        LD A, 20                ; Pattern 20 = Explosion
        LD (DE), A
        INC DE
        LD A, (FRAME_CNT)
        AND 4
        LD A, 9                 ; Lt Red
        JR Z, .rs_ec
        LD A, 11                ; Lt Yellow
.rs_ec:
        LD (DE), A
        INC DE

.rs_cursor:
        ; 2. Switch Reticle Cursor (blinks gently)
        LD A, (CURSOR_SW)
        LD L, A
        LD H, 0
        ADD HL, HL
        LD B, H
        LD C, L
        ADD HL, HL
        ADD HL, BC
        LD BC, CUR_SWITCHES
        ADD HL, BC
        LD B, (HL)              ; gx
        INC HL
        LD C, (HL)              ; gy
        ; py = gy*16 + 16 - 1
        LD A, C
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, 15
        LD (DE), A
        INC DE
        ; px = gx*16
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        LD (DE), A
        INC DE
        LD A, 16                ; Pattern 16 = Reticle
        LD (DE), A
        INC DE
        LD A, (FRAME_CNT)
        AND 16
        LD A, 15                ; White
        JR Z, .rs_cc
        LD A, 11                ; Lt Yellow
.rs_cc:
        LD (DE), A
        INC DE

        ; 3. Red Signal Hold Ring (if active)
        LD A, (HOLD_SW)
        CP $FF
        JR Z, .rs_warn
        LD L, A
        LD H, 0
        ADD HL, HL
        LD B, H
        LD C, L
        ADD HL, HL
        ADD HL, BC
        LD BC, CUR_SWITCHES
        ADD HL, BC
        LD B, (HL)
        INC HL
        LD C, (HL)
        LD A, C
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, 15
        LD (DE), A
        INC DE
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        LD (DE), A
        INC DE
        LD A, 28                ; Pattern 28 = Hold Ring
        LD (DE), A
        INC DE
        LD A, 8                 ; Med Red
        LD (DE), A
        INC DE

.rs_warn:
        ; 4. Spawn Warning '!' (flashing before new train enters)
        LD A, (SPAWN_WARN_ID)
        CP $FF
        JR Z, .rs_req
        LD A, (FRAME_CNT)
        AND 8
        JR Z, .rs_req           ; blink
        LD A, (SPAWN_WARN_ID)
        ADD A, A
        ADD A, A
        LD L, A
        LD H, 0
        LD BC, CUR_SPAWNS
        ADD HL, BC
        LD B, (HL)              ; gx
        INC HL
        LD C, (HL)              ; gy
        LD A, C
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, 15
        LD (DE), A
        INC DE
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        LD (DE), A
        INC DE
        LD A, 24                ; Pattern 24 = Warning '!'
        LD (DE), A
        INC DE
        LD A, 11                ; Lt Yellow
        LD (DE), A
        INC DE

.rs_req:
        ; 4b. Pulsing Station Request Target Marker (Pattern 32)
        LD A, (GAME_STATE)
        CP 1
        JR NZ, .rs_trains
        LD A, (FRAME_CNT)
        AND 16
        JR Z, .rs_trains
        LD A, (REQ_STN_IDX)
        LD B, A
        ADD A, A
        ADD A, B                ; *3
        LD L, A
        LD H, 0
        LD BC, CUR_STATIONS
        ADD HL, BC
        LD B, (HL)              ; gx
        INC HL
        LD C, (HL)              ; gy
        LD A, C
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, 15
        LD (DE), A
        INC DE
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, A
        ADD A, A
        LD (DE), A
        INC DE
        LD A, 32                ; Pattern 32 = Station Request Diamond
        LD (DE), A
        INC DE
        LD A, 15                ; Bright White pulse
        LD (DE), A
        INC DE

.rs_trains:
        ; 5. Active Trains (up to 6)
        LD IX, TRAINS
        LD B, MAX_TRAINS
.rs_tloop:
        LD A, (IX+TR_ACTIVE)
        OR A
        JR Z, .rs_tnext
        ; Y = TR_PY - 1
        LD A, (IX+TR_PY)
        DEC A
        LD (DE), A
        INC DE
        ; X = TR_PX
        LD A, (IX+TR_PX)
        LD (DE), A
        INC DE
        ; Pattern = TR_DIR * 4
        LD A, (IX+TR_DIR)
        ADD A, A
        ADD A, A
        LD (DE), A
        INC DE
        ; EXPRESS trains flash white every 8 frames so player spots fast trains!
        LD A, (IX+TR_TYPE)
        CP 1
        JR NZ, .rs_norm_col
        LD A, (FRAME_CNT)
        AND 8
        JR Z, .rs_norm_col
        LD A, 15                ; White flash for EXPRESS
        JR .rs_set_col
.rs_norm_col:
        LD A, (IX+TR_COL)
        AND 3
        LD HL, TRAIN_COLOR_TBL
        ADD A, L
        LD L, A
        JR NC, .rs_tc
        INC H
.rs_tc:
        LD A, (HL)
.rs_set_col:
        LD (DE), A
        INC DE
.rs_tnext:
        PUSH BC
        LD BC, TRAIN_SIZE
        ADD IX, BC
        POP BC
        DJNZ .rs_tloop

        CALL FLUSH_SAT
        RET

TRAIN_COLOR_TBL:
        DB 9, 7, 11, 3          ; Lt Red, Cyan, Lt Yellow, Lt Green

; =============================================================================
; Pause & Game Over Overlays
; =============================================================================
DRAW_PAUSE_BAR:
        LD B, 0
        LD C, 23
        LD HL, STR_PAUSED
        CALL PRINT_STR
        RET

DRAW_TOAST_BAR:
        LD A, (TOAST_ID)
        CP 1
        JR Z, .dt_cmb
        CP 2
        JR Z, .dt_nm
        JP DRAW_BOTTOM_BAR
.dt_cmb:
        LD B, 0
        LD C, 23
        LD HL, STR_TOAST_CMB
        CALL PRINT_STR
        LD A, (COMBO)
        ADD A, '0' - 32
        LD B, 20
        LD C, 23
        CALL PUT_TILE
        RET
.dt_nm:
        LD B, 0
        LD C, 23
        LD HL, STR_TOAST_NM
        CALL PRINT_STR
        RET

DRAW_GAMEOVER_OVERLAY:
        ; Draw clean centered box on rows 7..16, cols 4..27 (24 cols wide)
        LD C, 7
.go_clr:
        LD B, 4
        PUSH BC
        CALL CALC_PNT_ADDR
        LD BC, 24
        XOR A
        CALL FILVRM
        POP BC
        INC C
        LD A, C
        CP 17
        JR C, .go_clr

        ; Top & bottom border lines
        LD B, 4
        LD C, 7
        CALL CALC_PNT_ADDR
        LD BC, 24
        LD A, 160
        CALL FILVRM
        LD B, 4
        LD C, 16
        CALL CALC_PNT_ADDR
        LD BC, 24
        LD A, 160
        CALL FILVRM

        ; Header: TRAIN CRASH! or SHIFT CLEAR! RK:X
        LD A, (SHIFT_CLEAR)
        OR A
        JR NZ, .go_shift
        LD B, 10
        LD C, 8
        LD HL, STR_GAMEOVER
        CALL PRINT_STR
        JR .go_stats
.go_shift:
        LD B, 7
        LD C, 8
        LD HL, STR_SHF_CLR
        CALL PRINT_STR
        LD HL, (SCORE_LO)
        LD DE, 300
        OR A
        SBC HL, DE
        LD A, 'S' - 32
        JR NC, .go_rk
        LD HL, (SCORE_LO)
        LD DE, 180
        OR A
        SBC HL, DE
        LD A, 'A' - 32
        JR NC, .go_rk
        LD HL, (SCORE_LO)
        LD DE, 90
        OR A
        SBC HL, DE
        LD A, 'B' - 32
        JR NC, .go_rk
        LD A, 'C' - 32
.go_rk:
        LD B, 23
        LD C, 8
        CALL PUT_TILE

.go_stats:
        LD B, 7
        LD C, 10
        LD HL, STR_GO_SCORE
        CALL PRINT_STR
        LD DE, (SCORE_LO)
        LD B, 15
        LD C, 10
        CALL PRINT_NUM5_X10

        LD B, 7
        LD C, 11
        LD HL, STR_GO_TIME
        CALL PRINT_STR
        LD A, (TIME_MIN)
        LD B, 15
        LD C, 11
        CALL PRINT_DEC2
        LD B, 17
        LD C, 11
        LD A, ':' - 32
        CALL PUT_TILE
        LD A, (TIME_SEC)
        LD B, 18
        LD C, 11
        CALL PRINT_DEC2

        ; Detail stats: STN:XX NM:XX MAXCMB:xX
        LD B, 5
        LD C, 13
        LD HL, STR_GO_DETAIL
        CALL PRINT_STR
        LD A, (STATIONS_HIT)
        LD B, 9
        LD C, 13
        CALL PRINT_DEC2
        LD A, (CLOSE_CALLS)
        LD B, 15
        LD C, 13
        CALL PRINT_DEC2
        LD A, (MAX_COMBO)
        ADD A, '0' - 32
        LD B, 26
        LD C, 13
        CALL PUT_TILE

        LD B, 7
        LD C, 15
        LD HL, STR_GO_RETRY
        CALL PRINT_STR
        RET

; -----------------------------------------------------------------------------
; UI Strings (English-only per MSX international release standard)
; -----------------------------------------------------------------------------
STR_TITLE_1:    DB "NOVA: RAILSWITCH", 0
STR_TITLE_2:    DB "MSX1 ENDLESS TRACK CONTROL", 0
STR_SEL_MAP:    DB "SELECT RAIL NETWORK:", 0
STR_MAP_1:      DB "1. GRAND LOOP", 0
STR_MAP_2:      DB "2. METRO CROSS", 0
STR_MAP_3:      DB "3. CHAOS YARD", 0
STR_MODE_END:   DB "<ENDLESS>   ", 0
STR_MODE_SHF:   DB "<SHIFT 90S> ", 0
STR_HI_LABEL:   DB "HI:", 0
STR_CTRL_1:     DB "ARROWS/JOY+SPC : SWITCH", 0
STR_CTRL_2:     DB "1-8:SW  X/B:HOLD  L/R:MODE", 0
STR_PRESS_START:DB "PRESS SPACE OR BUTTON", 0

STR_HUD_ROW0:   DB "SCORE 000000  TIME 00:00  MAP ", 0
STR_HUD_ROW1:   DB "LV:1  TRN:2  CMB:X1 SIG:RDY     ", 0
STR_BOT_BAR:    DB "1-8:SW  ARW+SPC:SW  X:HOLD  P:PS", 0
STR_PAUSED:     DB "  ** PAUSED - PRESS P/ESC **    ", 0
STR_TOAST_CMB:  DB "  ** STATION COMBO X1! **       ", 0
STR_TOAST_NM:   DB "  ** CLOSE CALL! +BONUS **      ", 0
STR_SIG_RDY:    DB "RDY", 0
STR_SIG_HLD:    DB "HLD", 0
STR_SIG_CLD:    DB "CLD", 0

STR_GAMEOVER:   DB "TRAIN CRASH!", 0
STR_SHF_CLR:    DB "SHIFT CLEAR! RK:", 0
STR_GO_SCORE:   DB "SCORE : ", 0
STR_GO_TIME:    DB "TIME  : ", 0
STR_GO_DETAIL:  DB "STN:00 NM:00 MAXCMB:X1", 0
STR_GO_RETRY:   DB "SPC:RETRY  ESC:MAP", 0
