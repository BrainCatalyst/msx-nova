#!/usr/bin/env python3
"""
PJ06-TETRIS V3b — MSX2 SCREEN 5 + VS CPU Edition (Plan B)
32KB Flat ROM Builder (leaves V1, V2, V3 untouched!)
Features:
  - Solo Modes (MARATHON / 40 LINES / ULTRA 2M): Full 10x10px = 100x200px giant well (identical to V3!)
  - VS CPU Mode (Plan B): Dual 8x8px (80x160px = official 10x20) 1P & CPU wells with 64px center HUD!
    * 3 CPU Difficulty Levels: EASY / NORM / HARD (frame-distributed Z80 heuristic AI, 60fps smooth!)
    * Modern Guideline Garbage Attack, Canceling, Red Incoming Warning Bars & 1-hole Gray Garbage Lines
    * Frameless pure-black HOLD & NEXT 1..3 windows centered in the 64px middle column
    * Session Win Counter (1P vs CPU) + Battle Log callouts (+4 SEND!, CANCEL!, YOU WIN!, CPU WIN!)
  - Full Phase 1-4 Core Engine + AY-3-8910 PSG 3ch BGM (TYPE-A/B/C/OFF) + PINCH Tempo-Up + 9 SFX
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from gen_tetris_assets_v3_sc5 import PAL_RGB333

def _build_palette_asm():
    vals = []
    for r, g, b in PAL_RGB333:
        vals.append(f"${((r & 7) << 4) | (b & 7):02X}")
        vals.append(f"${g & 7:02X}")
    return "\n".join("    DB " + ", ".join(vals[i:i+8]) for i in range(0, len(vals), 8))

def _signed_byte(v):
    return v & 0xFF

def _format_kick_table(table):
    return "\n".join(
        "    DB " + ", ".join(f"${_signed_byte(dx):02X}, ${_signed_byte(dy):02X}" for dx, dy in trans)
        for trans in table
    )

def _build_title_mosaic():
    art = [
        "..........",
        "...1111...",
        "..........",
        ".55..3..44",
        "..5533344.",
        "..........",
        ".6..22..7.",
        ".66622777.",
        "..........",
        "..333.55..",
        "...3..55..",
        ".44..66.22",
        "44.1111622",
    ]
    grid = [[0 if ch == '.' else int(ch) for ch in row] for row in art]
    return "\n".join("    DB " + ",".join(str(v) for v in row) for row in grid)

def _build_psg_music_asm():
    note_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    name_to_idx = {"R": 0}
    periods = []
    idx = 1
    for octv in range(2, 6):
        for semi, nm in enumerate(note_names):
            midi = (octv + 1) * 12 + semi
            freq = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            tp = max(1, min(4095, int(round(111860.78 / freq))))
            name_to_idx[f"{nm}{octv}"] = idx
            periods.append(tp)
            idx += 1

    def enc_track(mel, bas):
        m_bytes = [name_to_idx[n] for n in mel]
        b_bytes = [name_to_idx[n] for n in bas]
        lines = []
        for i in range(0, 64, 16):
            lines.append("    DB " + ",".join(str(x) for x in m_bytes[i:i+16]))
        for i in range(0, 64, 16):
            lines.append("    DB " + ",".join(str(x) for x in b_bytes[i:i+16]))
        return "\n".join(lines)

    a_mel = [
        "E5","R","B4","C5","D5","R","C5","B4", "A4","R","A4","C5","E5","R","D5","C5",
        "B4","R","B4","C5","D5","R","E5","R",  "C5","R","A4","R","A4","R","R","R",
        "R","D5","R","F5","A5","R","G5","F5",  "E5","R","R","C5","E5","R","D5","C5",
        "B4","R","B4","C5","D5","R","E5","R",  "C5","R","A4","R","A4","R","R","R",
    ]
    a_bas = [
        "E2","E3","E2","E3","E2","E3","E2","E3", "A2","A3","A2","A3","A2","A3","A2","A3",
        "G#2","E3","G#2","E3","E2","E3","G#2","E3", "A2","A3","A2","A3","A2","B2","C3","R",
        "D2","D3","D2","D3","D2","D3","D2","D3", "A2","A3","A2","A3","A2","A3","A2","A3",
        "G#2","E3","G#2","E3","E2","E3","G#2","E3", "A2","A3","A2","A3","A2","E2","A2","R",
    ]
    b_mel = [
        "E5","R","B4","E5","G5","R","F#5","E5", "D5","R","B4","D5","F#5","R","E5","D5",
        "C5","R","G4","C5","E5","R","D5","C5",  "B4","R","F#4","B4","D#5","R","B4","R",
        "E5","G5","B5","G5","E5","G5","B5","G5","D5","F#5","A5","F#5","D5","F#5","A5","F#5",
        "C5","E5","G5","E5","D5","F#5","A5","F#5","E5","R","B4","R","E5","R","R","R",
    ]
    b_bas = [
        "E2","E3","E2","E3","E2","E3","E2","E3", "D2","D3","D2","D3","D2","D3","D2","D3",
        "C2","C3","C2","C3","C2","C3","C2","C3", "B2","B3","B2","B3","B2","F#2","B2","R",
        "E2","E3","E2","E3","E2","E3","E2","E3", "D2","D3","D2","D3","D2","D3","D2","D3",
        "C2","C3","C2","C3","D2","D3","D2","D3", "E2","E3","B2","E3","E2","R","R","R",
    ]
    c_mel = [
        "D5","A4","F4","A4","D5","F5","E5","D5", "C#5","A4","E4","A4","C#5","E5","G5","E5",
        "F5","D5","A4","D5","F5","A5","G5","F5", "E5","C#5","A4","C#5","E5","G5","F5","E5",
        "A#4","D5","F5","D5","A#4","D5","F5","D5","A4","D5","F5","D5","A4","D5","F5","D5",
        "G4","A#4","D5","E5","A4","C#5","E5","G5","F5","E5","D5","C#5","D5","R","R","R",
    ]
    c_bas = [
        "D2","R","D3","R","F2","R","A2","R",  "A2","R","A3","R","G2","R","E2","R",
        "D2","R","F2","R","A2","R","D3","R",  "A2","R","E2","R","A2","R","C#3","R",
        "A#2","R","F2","R","A#2","R","D3","R","A2","R","F2","R","D2","R","A2","R",
        "G2","R","A#2","R","A2","R","E2","R", "D2","R","A2","R","D2","R","R","R",
    ]
    note_lines = ["    DW " + ",".join(str(x) for x in periods[i:i+8]) for i in range(0, len(periods), 8)]
    return (
        "PSG_NOTE_TBL:\n" + "\n".join(note_lines) + "\n"
        "BGM_TRACK_PTRS:\n    DW BGM_TRK_A, BGM_TRK_B, BGM_TRK_C\n"
        "BGM_TRK_A:\n" + enc_track(a_mel, a_bas) + "\n"
        "BGM_TRK_B:\n" + enc_track(b_mel, b_bas) + "\n"
        "BGM_TRK_C:\n" + enc_track(c_mel, c_bas) + "\n"
    )

def make_tetris_v3b_sc5_z80():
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

    KICK_JLSTZ = [
        [(0,0), (-1,0), (-1,-1), (0,+2), (-1,+2)],
        [(0,0), (+1,0), (+1,-1), (0,+2), (+1,+2)],
        [(0,0), (+1,0), (+1,+1), (0,-2), (+1,-2)],
        [(0,0), (+1,0), (+1,+1), (0,-2), (+1,-2)],
        [(0,0), (+1,0), (+1,-1), (0,+2), (+1,+2)],
        [(0,0), (-1,0), (-1,-1), (0,+2), (-1,+2)],
        [(0,0), (-1,0), (-1,+1), (0,-2), (-1,-2)],
        [(0,0), (-1,0), (-1,+1), (0,-2), (-1,-2)],
    ]
    KICK_I = [
        [(0,0), (-2,0), (+1,0), (-2,+1), (+1,-2)],
        [(0,0), (-1,0), (+2,0), (-1,-2), (+2,+1)],
        [(0,0), (-1,0), (+2,0), (-1,-2), (+2,+1)],
        [(0,0), (+2,0), (-1,0), (+2,-1), (-1,+2)],
        [(0,0), (+2,0), (-1,0), (+2,-1), (-1,+2)],
        [(0,0), (+1,0), (-2,0), (+1,+2), (-2,-1)],
        [(0,0), (+1,0), (-2,0), (+1,+2), (-2,-1)],
        [(0,0), (-2,0), (+1,0), (-2,+1), (+1,-2)],
    ]
    kick_jlstz_asm = _format_kick_table(KICK_JLSTZ)
    kick_i_asm = _format_kick_table(KICK_I)
    title_mosaic_asm = _build_title_mosaic()
    psg_music_asm = _build_psg_music_asm()
    palette_asm = _build_palette_asm()

    return f"""; PJ06-TETRIS V3b — MSX2 SCREEN 5 + VS CPU Edition (Plan B)
; --- MSX2 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5
RG8SAV      EQU $FFE7
RG9SAV      EQU $FFE8

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
VDP_PAL     EQU $9A
VDP_IND     EQU $9B
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- RAM ($D600-$DF7F) ---
CPU_DISP_CUR EQU $D600      ; 200B CPU visible 10x20 cell IDs
CPU_DISP_PRV EQU $D700      ; 200B CPU previous visible 10x20 cell IDs
RAM_DISP_CUR EQU $D800      ; 200B 1P visible 10x20 cell IDs
RAM_DISP_PRV EQU $D900      ; 200B 1P previous visible 10x20 cell IDs
CPU_BOARD    EQU $DA00      ; 240B CPU 10x24 board grid (1..7=pieces, 11=garbage)
RAM_BOARD    EQU $DB00      ; 240B 1P 10x24 board grid (1..7=pieces, 11=garbage)

; --- Persistent Session Config & High Scores ($DC00-$DC1F) ---
PERS_BASE   EQU $DC00
CFG_MODE    EQU $DC00       ; 0=MARATHON, 1=40 LINES, 2=ULTRA 2M, 3=VS CPU
CFG_DAS_OPT EQU $DC01       ; 0=STD (9F/2F), 1=FAST (7F/1F)
CFG_GHOST   EQU $DC02       ; 1=ON, 0=OFF
MENU_CUR    EQU $DC03       ; 0..7 (0..3 modes, 4=DAS, 5=GHOST, 6=BGM, 7=CPU)
HI_MARA     EQU $DC04       ; 3B
HI_ULTRA    EQU $DC07       ; 3B
HI_SPRINT_F EQU $DC0A       ; 2B
HI_SPRINT_M EQU $DC0C
HI_SPRINT_S EQU $DC0D
CFG_BGM     EQU $DC0E       ; 0=TYPE-A, 1=TYPE-B, 2=TYPE-C, 3=OFF
CFG_CPU_LV  EQU $DC0F       ; 0=EASY, 1=NORM, 2=HARD
VS_P1_WINS  EQU $DC10       ; 1P session wins
VS_CPU_WINS EQU $DC11       ; CPU session wins

; --- Volatile 1P Game Variables ($DD00-$DDBF) ---
VAR_BASE    EQU $DD00
V_FRAME     EQU $DD00
V_RNG       EQU $DD01
V_KEY_L     EQU $DD02
V_KEY_L_O   EQU $DD03
V_KEY_R     EQU $DD04
V_KEY_R_O   EQU $DD05
V_KEY_D     EQU $DD06
V_KEY_D_O   EQU $DD07
V_KEY_U     EQU $DD08
V_KEY_U_O   EQU $DD09
V_KEY_SP    EQU $DD0A
V_KEY_SP_O  EQU $DD0B
V_KEY_CW    EQU $DD0C
V_KEY_CW_O  EQU $DD0D
V_KEY_CCW   EQU $DD0E
V_KEY_CCW_O EQU $DD0F
V_KEY_HLD   EQU $DD10
V_KEY_HLD_O EQU $DD11
V_KEY_PSE   EQU $DD12
V_KEY_PSE_O EQU $DD13
V_KEY_Q     EQU $DD14
V_KEY_Q_O   EQU $DD15
V_DAS_L     EQU $DD16
V_DAS_R     EQU $DD17

CFG_DAS     EQU $DD18
CFG_ARR     EQU $DD19

G_STATE     EQU $DD1A       ; 0=TITLE, 1=PLAYING, 2=PAUSED, 3=RESULT
G_RESULT    EQU $DD1B       ; 0=GAME OVER, 1=40L CLEAR, 2=TIME UP, 3=YOU WIN, 4=CPU WIN
G_NEW_REC   EQU $DD1C
G_SCORE     EQU $DD1D       ; 3B
G_LINES     EQU $DD20       ; 2B
G_LEVEL     EQU $DD22
G_DROP_TMR  EQU $DD23
G_DROP_SPD  EQU $DD24
G_DIRTY     EQU $DD25
HUD_DIRTY   EQU $DD26
G_SEC_F     EQU $DD27
G_SEC       EQU $DD28
G_MIN       EQU $DD29
G_TOTAL_F   EQU $DD2A       ; 2B
G_LOCK_TMR  EQU $DD2C
G_LOCK_RST  EQU $DD2D
G_LOCK_ON   EQU $DD2E
G_ARE_TMR   EQU $DD2F
G_CLR_TMR   EQU $DD30
CLR_CNT     EQU $DD31
CLR_ROWS    EQU $DD32       ; 4B
G_TSPIN     EQU $DD36
G_B2B       EQU $DD37
G_REN       EQU $DD38
G_MAX_REN   EQU $DD39
G_TSPIN_CNT EQU $DD3A
P_TYPE      EQU $DD3B
P_ROT       EQU $DD3C
P_X         EQU $DD3D
P_Y         EQU $DD3E
P_GHOST_Y   EQU $DD3F
P_LOWEST_Y  EQU $DD40
P_HOLD      EQU $DD41
P_HOLD_USED EQU $DD42
P_LAST_ROT  EQU $DD43
P_KICK_IDX  EQU $DD44
SFX_TMR     EQU $DD45
SFX_TYPE    EQU $DD46
BGM_TMR     EQU $DD47
BGM_IDX     EQU $DD48
BOX_DIRTY   EQU $DD49
LOG_BUF_0   EQU $DD50       ; 24B
LOG_BUF_1   EQU $DD68       ; 24B
LOG_BUF_2   EQU $DD80       ; 24B
BAG_CUR     EQU $DD98       ; 7B
BAG_NXT     EQU $DD9F       ; 7B
BAG_IDX     EQU $DDA6
G_PINCH     EQU $DDA7
BGM_VOL_A   EQU $DDA8
BGM_VOL_B   EQU $DDA9
SFX_STEP    EQU $DDAA

; Temp & Formatting ($DE00-$DE4F)
TMP_0       EQU $DE00
TMP_1       EQU $DE01
TMP_2       EQU $DE02
TMP_3       EQU $DE03
TMP_4       EQU $DE04
TMP_5       EQU $DE05
TMP_6       EQU $DE06
TMP_7       EQU $DE07
SC_TMP      EQU $DE08       ; 3B
NUM_STR     EQU $DE10       ; 12B
TIME_STR    EQU $DE20       ; 8B
CMD_BUF     EQU $DE30       ; 16B
TXT_COL     EQU $DE40
TXT_X       EQU $DE41
TXT_Y       EQU $DE42

; --- Volatile VS CPU Variables ($DF00-$DF4F) ---
VS_BASE     EQU $DF00
P1_GARB_Q   EQU $DF00       ; Pending garbage lines for 1P (0..20)
CPU_GARB_Q  EQU $DF01       ; Pending garbage lines for CPU (0..20)
GARB_DIRTY  EQU $DF02       ; 1=redraw incoming garbage warning bars
CPU_TYPE    EQU $DF03
CPU_ROT     EQU $DF04
CPU_X       EQU $DF05
CPU_Y       EQU $DF06
CPU_DIRTY   EQU $DF07
CPU_CLR_TMR EQU $DF08
CPU_CLR_CNT EQU $DF09
CPU_CLR_ROWS EQU $DF0A      ; 4B
CPU_ARE_TMR EQU $DF0E
CPU_B2B     EQU $DF0F
CPU_REN     EQU $DF10
CPU_BAG     EQU $DF11       ; 7B
CPU_BAG_IDX EQU $DF18
AI_STATE    EQU $DF19       ; 0=INIT, 1=SEARCHING, 2=MOVING
AI_TRY_ROT  EQU $DF1A
AI_TRY_X    EQU $DF1B       ; signed -2..9
AI_BEST_ROT EQU $DF1C
AI_BEST_X   EQU $DF1D
AI_BEST_SC  EQU $DF1E       ; 2B signed 16-bit best score
AI_MOVE_TMR EQU $DF20
AI_COL_H    EQU $DF21       ; 10B column heights (0..20)
AI_SIM_Y    EQU $DF2B
AI_TMP_ROT  EQU $DF2C
AI_TMP_X    EQU $DF2D
AI_LINES    EQU $DF2E
AI_HOLES    EQU $DF2F
AI_AGGH     EQU $DF30       ; 2B
AI_BUMP     EQU $DF32
AI_VALID    EQU $DF33       ; 1 if at least one valid move found
VS_ATK_TMP  EQU $DF34

    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI

    LD A, 5
    CALL CHGMOD
    DI
    LD A, (RG9SAV)
    OR $80
    LD (RG9SAV), A
    LD B, A
    LD C, 9
    CALL VDP_WR_REG
    LD A, (RG8SAV)
    OR $02
    LD (RG8SAV), A
    LD B, A
    LD C, 8
    CALL VDP_WR_REG
    LD B, $02
    LD C, 7
    CALL VDP_WR_REG
    CALL SC5_LOAD_PALETTE
    CALL SC5_UPLOAD_SHEETS
    CALL PSG_INIT
    EI

    ; Zero-clear ALL game RAM ($D600-$DF7F) at cold boot
    LD HL, CPU_DISP_CUR
    LD DE, CPU_DISP_CUR + 1
    LD BC, $097F
    LD (HL), 0
    LDIR
    LD A, 1
    LD (CFG_GHOST), A
    LD (CFG_CPU_LV), A      ; Default CPU = NORM
    LD A, $FF
    LD (HI_SPRINT_F), A
    LD (HI_SPRINT_F+1), A
    LD A, $53
    LD (V_RNG), A

    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    LD A, (G_DIRTY)
    OR A
    JR Z, .no_well
    XOR A
    LD (G_DIRTY), A
    LD A, (G_STATE)
    CP 1
    JR Z, .dr_w
    CP 3
    JR Z, .dr_w
    JR .no_well
.dr_w:
    CALL SC5_RENDER_WELL_DIFF
.no_well:
    LD A, (CPU_DIRTY)
    OR A
    JR Z, .no_cwell
    XOR A
    LD (CPU_DIRTY), A
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_cwell
    LD A, (G_STATE)
    CP 1
    JR Z, .dr_cw
    CP 3
    JR Z, .dr_cw
    JR .no_cwell
.dr_cw:
    CALL SC5_RENDER_CPU_WELL_DIFF
.no_cwell:
    LD A, (GARB_DIRTY)
    OR A
    JR Z, .no_garb
    XOR A
    LD (GARB_DIRTY), A
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_garb
    LD A, (G_STATE)
    OR A
    JR Z, .no_garb
    CALL SC5_DRAW_GARB_BARS
.no_garb:
    LD A, (BOX_DIRTY)
    OR A
    JR Z, .no_box
    XOR A
    LD (BOX_DIRTY), A
    LD A, (G_STATE)
    OR A
    JR Z, .no_box
    CALL SC5_DRAW_HOLD_AND_NEXT
.no_box:
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    LD A, (G_STATE)
    OR A
    JR Z, .hud_title
    CALL SC5_DRAW_HUD_STATS
    JR .no_hud
.hud_title:
    CALL TITLE_DRAW_MENU_ONLY
.no_hud:

    CALL READ_INPUT
    LD A, (G_STATE)
    OR A
    JR Z, .st_title
    CP 1
    JR Z, .st_play
    CP 2
    JR Z, .st_pause
    CALL RESULT_UPDATE
    JR .after_upd
.st_title:
    CALL TITLE_UPDATE
    JR .after_upd
.st_play:
    CALL TET_UPDATE
    LD A, (G_STATE)
    CP 1
    JR NZ, .after_upd
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .after_upd
    CALL CPU_UPDATE
    JR .after_upd
.st_pause:
    CALL PAUSE_UPDATE
.after_upd:
    CALL PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; MSX2 V9938 SCREEN 5 LOW-LEVEL DRIVERS
; ============================================================================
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

SC5_LOAD_PALETTE:
    LD B, 0
    LD C, 16
    CALL VDP_WR_REG
    LD HL, DATA_PALETTE
    LD B, 32
.pal_lp:
    LD A, (HL)
    OUT (VDP_PAL), A
    INC HL
    DJNZ .pal_lp
    RET

SC5_SET_WR:
    OUT (VDP_CTRL), A
    LD A, $8E
    OUT (VDP_CTRL), A
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    AND $3F
    OR $40
    OUT (VDP_CTRL), A
    RET

SC5_SET_RD:
    OUT (VDP_CTRL), A
    LD A, $8E
    OUT (VDP_CTRL), A
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    AND $3F
    OUT (VDP_CTRL), A
    RET

SC5_WAIT_CMD:
    DI
    LD A, 2
    OUT (VDP_CTRL), A
    LD A, $8F
    OUT (VDP_CTRL), A
.wc_lp:
    IN A, (VDP_CTRL)
    AND 1
    JR NZ, .wc_lp
    XOR A
    OUT (VDP_CTRL), A
    LD A, $8F               ; Restore R#15 = 0 for BIOS ISR!
    OUT (VDP_CTRL), A
    EI
    RET

SC5_EXEC_HMMV:
    CALL SC5_WAIT_CMD
    DI
    LD A, 36
    OUT (VDP_CTRL), A
    LD A, $91
    OUT (VDP_CTRL), A
    LD HL, CMD_BUF
    LD B, 11
.hmv_lp:
    LD A, (HL)
    OUT (VDP_IND), A
    INC HL
    DJNZ .hmv_lp
    EI
    RET

SC5_EXEC_HMMM:
    CALL SC5_WAIT_CMD
    DI
    LD A, 32
    OUT (VDP_CTRL), A
    LD A, $91
    OUT (VDP_CTRL), A
    LD HL, CMD_BUF
    LD B, 15
.hmm_lp:
    LD A, (HL)
    OUT (VDP_IND), A
    INC HL
    DJNZ .hmm_lp
    EI
    RET

SC5_FILL_RECT:
    LD H, A
    RLCA
    RLCA
    RLCA
    RLCA
    OR H
    LD (CMD_BUF+8), A
    LD A, B
    LD (CMD_BUF+0), A
    XOR A
    LD (CMD_BUF+1), A
    LD A, C
    LD (CMD_BUF+2), A
    XOR A
    LD (CMD_BUF+3), A
    LD A, D
    LD (CMD_BUF+4), A
    XOR A
    LD (CMD_BUF+5), A
    LD A, E
    LD (CMD_BUF+6), A
    XOR A
    LD (CMD_BUF+7), A
    XOR A
    LD (CMD_BUF+9), A
    LD A, $C0
    LD (CMD_BUF+10), A
    JP SC5_EXEC_HMMV

SC5_BLIT_BLK10:
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD (CMD_BUF+0), A
    XOR A
    LD (CMD_BUF+1), A
    LD (CMD_BUF+2), A
    LD A, 1
    LD (CMD_BUF+3), A
    LD A, B
    LD (CMD_BUF+4), A
    XOR A
    LD (CMD_BUF+5), A
    LD A, C
    LD (CMD_BUF+6), A
    XOR A
    LD (CMD_BUF+7), A
    LD A, 10
    LD (CMD_BUF+8), A
    XOR A
    LD (CMD_BUF+9), A
    LD A, 10
    LD (CMD_BUF+10), A
    XOR A
    LD (CMD_BUF+11), A
    LD (CMD_BUF+12), A
    LD (CMD_BUF+13), A
    LD A, $D0
    LD (CMD_BUF+14), A
    JP SC5_EXEC_HMMM

SC5_BLIT_BLK8:
    ADD A, A
    ADD A, A
    ADD A, A                ; SX = A * 8 (idx 0..11 -> 0..88)
    LD (CMD_BUF+0), A
    XOR A
    LD (CMD_BUF+1), A
    LD A, 16
    LD (CMD_BUF+2), A       ; SY = 272
    LD A, 1
    LD (CMD_BUF+3), A
    LD A, B
    LD (CMD_BUF+4), A
    XOR A
    LD (CMD_BUF+5), A
    LD A, C
    LD (CMD_BUF+6), A
    XOR A
    LD (CMD_BUF+7), A
    LD A, 8
    LD (CMD_BUF+8), A
    XOR A
    LD (CMD_BUF+9), A
    LD A, 8
    LD (CMD_BUF+10), A
    XOR A
    LD (CMD_BUF+11), A
    LD (CMD_BUF+12), A
    LD (CMD_BUF+13), A
    LD A, $D0
    LD (CMD_BUF+14), A
    JP SC5_EXEC_HMMM

SC5_UPLOAD_SHEETS:
    ; 10 rows of 55 bytes to Page 1 y=256..265
    LD DE, DATA_BLK10
    LD HL, $0000
    LD C, 10
.u10_r:
    PUSH BC
    PUSH HL
    LD A, 2
    CALL SC5_SET_WR
    EX DE, HL
    LD B, 55
.u10_b:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DJNZ .u10_b
    EX DE, HL
    POP HL
    LD BC, 128
    ADD HL, BC
    POP BC
    DEC C
    JR NZ, .u10_r

    ; 8 rows of 48 bytes (12 blocks x 8x8) to Page 1 y=272..279
    LD DE, DATA_BLK8
    LD HL, $0800
    LD C, 8
.u8_r:
    PUSH BC
    PUSH HL
    LD A, 2
    CALL SC5_SET_WR
    EX DE, HL
    LD B, 48
.u8_b:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DJNZ .u8_b
    EX DE, HL
    POP HL
    LD BC, 128
    ADD HL, BC
    POP BC
    DEC C
    JR NZ, .u8_r
    RET

SC5_UPLOAD_BANNER:
    CALL SC5_WAIT_CMD
    DI
    XOR A
    LD HL, $0000
    CALL SC5_SET_WR
    LD HL, DATA_TITLE_BANNER
    LD D, 32
.bn_lp:
    LD B, 0
.bn_b:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DJNZ .bn_b
    DEC D
    JR NZ, .bn_lp
    EI
    RET

SC5_PLOT_PX:
    PUSH BC
    LD A, C
    AND $80
    RLCA
    LD D, A
    LD A, C
    AND $7F
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    SRL A
    OR L
    LD L, A
    DI
    LD A, D
    CALL SC5_SET_RD
    IN A, (VDP_DATA)
    LD E, A
    BIT 0, B
    JR NZ, .px_odd
    LD A, E
    AND $0F
    LD E, A
    LD A, (TXT_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    OR E
    JR .px_wr
.px_odd:
    LD A, E
    AND $F0
    LD E, A
    LD A, (TXT_COL)
    OR E
.px_wr:
    PUSH AF
    LD A, D
    CALL SC5_SET_WR
    POP AF
    OUT (VDP_DATA), A
    EI
    POP BC
    RET

SC5_DRAW_STR:
    LD (TXT_COL), A
    CALL SC5_WAIT_CMD
.ds_lp:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SC5_PLOT_CHAR
    POP HL
    INC HL
    JR .ds_lp

SC5_PLOT_CHAR:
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
    LD (TMP_2), A
    INC HL
    PUSH BC
    LD D, 6
.pc_row:
    PUSH DE
    PUSH HL
    LD E, (HL)
    LD A, (TMP_2)
    OR A
    JR Z, .pc_rn
    PUSH BC
    LD D, A
.pc_bit:
    SLA E
    JR NC, .pc_sk
    PUSH DE
    CALL SC5_PLOT_PX
    POP DE
.pc_sk:
    INC B
    DEC D
    JR NZ, .pc_bit
    POP BC
.pc_rn:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .pc_row
    POP BC
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

; Draw Metallic Well Bezel Frame around arbitrary well:
; Input: B = interior_x, C = interior_y, D = interior_w (100 or 80), E = interior_h (200/160/130)
SC5_DRAW_BEZEL_ANY:
    LD A, B
    LD (TMP_0), A           ; interior_x
    LD A, C
    LD (TMP_1), A           ; interior_y
    LD A, D
    LD (TMP_2), A           ; interior_w
    LD A, E
    LD (TMP_3), A           ; interior_h
    ; Left outer dark blue (x-4, w=2)
    LD A, (TMP_0)
    SUB 4
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD D, 2
    LD A, (TMP_3)
    LD E, A
    LD A, 4
    CALL SC5_FILL_RECT
    ; Left inner white rail (x-2, w=2)
    LD A, (TMP_0)
    SUB 2
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD D, 2
    LD A, (TMP_3)
    LD E, A
    LD A, 15
    CALL SC5_FILL_RECT
    ; Right inner white rail (x+w, w=2)
    LD A, (TMP_0)
    LD HL, TMP_2
    ADD A, (HL)
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD D, 2
    LD A, (TMP_3)
    LD E, A
    LD A, 15
    CALL SC5_FILL_RECT
    ; Right outer dark blue (x+w+2, w=2)
    LD A, (TMP_0)
    LD HL, TMP_2
    ADD A, (HL)
    ADD A, 2
    LD B, A
    LD A, (TMP_1)
    LD C, A
    LD D, 2
    LD A, (TMP_3)
    LD E, A
    LD A, 4
    CALL SC5_FILL_RECT
    ; Floor white rail (x-4, y+h, w+8, h=2)
    LD A, (TMP_0)
    SUB 4
    LD B, A
    LD A, (TMP_1)
    LD HL, TMP_3
    ADD A, (HL)
    LD C, A
    LD A, (TMP_2)
    ADD A, 8
    LD D, A
    LD E, 2
    LD A, 15
    CALL SC5_FILL_RECT
    ; Floor dark blue (x-4, y+h+2, w+8, h=2)
    LD A, (TMP_0)
    SUB 4
    LD B, A
    LD A, (TMP_1)
    LD HL, TMP_3
    ADD A, (HL)
    ADD A, 2
    LD C, A
    LD A, (TMP_2)
    ADD A, 8
    LD D, A
    LD E, 2
    LD A, 4
    CALL SC5_FILL_RECT
    RET

; ============================================================================
; STATE 0: TITLE SCREEN (4 Modes incl. VS CPU + 4 Options incl. CPU Difficulty)
; ============================================================================
ENTER_TITLE:
    XOR A
    LD (G_STATE), A
    LD (G_DIRTY), A
    LD (CPU_DIRTY), A
    LD (BOX_DIRTY), A
    LD (HUD_DIRTY), A
    LD (GARB_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS

    LD B, 0
    LD C, 64
    LD D, 128
    LD E, 148
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 128
    LD C, 64
    LD D, 128
    LD E, 148
    LD A, 2
    CALL SC5_FILL_RECT

    CALL SC5_UPLOAD_BANNER

    ; Center 10x13 10x10px Showcase Well
    LD B, 78
    LD C, 74
    LD D, 100
    LD E, 130
    LD A, 1
    CALL SC5_FILL_RECT
    LD B, 78
    LD C, 74
    LD D, 100
    LD E, 130
    CALL SC5_DRAW_BEZEL_ANY

    LD HL, TITLE_MOSAIC
    LD C, 74
    LD E, 13
.tm_r:
    PUSH DE
    LD B, 78
    LD D, 10
.tm_c:
    LD A, (HL)
    OR A
    JR Z, .tm_sk
    PUSH HL
    PUSH BC
    PUSH DE
    CALL SC5_BLIT_BLK10
    POP DE
    POP BC
    POP HL
.tm_sk:
    INC HL
    LD A, B
    ADD A, 10
    LD B, A
    DEC D
    JR NZ, .tm_c
    LD A, C
    ADD A, 10
    LD C, A
    POP DE
    DEC E
    JR NZ, .tm_r

    ; Left Panel Static Labels
    LD HL, STR_T_MODE
    LD B, 6
    LD C, 70
    LD A, 12
    CALL SC5_DRAW_STR
    LD B, 6
    LD C, 118
    LD D, 62
    LD E, 1
    LD A, 12
    CALL SC5_FILL_RECT
    LD HL, STR_T_OPT
    LD B, 6
    LD C, 123
    LD A, 12
    CALL SC5_DRAW_STR
    LD B, 6
    LD C, 173
    LD D, 62
    LD E, 1
    LD A, 14
    CALL SC5_FILL_RECT
    LD HL, STR_T_GO1
    LD B, 6
    LD C, 180
    LD A, 3
    CALL SC5_DRAW_STR
    LD HL, STR_T_GO2
    LD B, 6
    LD C, 190
    LD A, 3
    CALL SC5_DRAW_STR

    ; Right Panel: Best Records + VS Record + Controls
    LD HL, STR_T_BEST
    LD B, 186
    LD C, 70
    LD A, 12
    CALL SC5_DRAW_STR

    LD HL, STR_M_MARA
    LD B, 186
    LD C, 80
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, HI_MARA
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 190
    LD C, 88
    LD A, 11
    CALL SC5_DRAW_STR

    LD HL, STR_M_40L
    LD B, 186
    LD C, 98
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, (HI_SPRINT_F)
    LD A, H
    AND L
    CP $FF
    JR NZ, .has_sp
    LD HL, STR_NO_TIME
    JR .dr_sp
.has_sp:
    LD A, (HI_SPRINT_M)
    LD B, A
    LD A, (HI_SPRINT_S)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
.dr_sp:
    LD B, 190
    LD C, 106
    LD A, 11
    CALL SC5_DRAW_STR

    LD HL, STR_M_ULT
    LD B, 186
    LD C, 116
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, HI_ULTRA
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 190
    LD C, 124
    LD A, 11
    CALL SC5_DRAW_STR

    ; VS CPU Win-Loss Record!
    LD HL, STR_M_VS
    LD B, 186
    LD C, 134
    LD A, 14
    CALL SC5_DRAW_STR
    CALL FMT_VS_SCORE
    LD HL, TIME_STR
    LD B, 190
    LD C, 142
    LD A, 11
    CALL SC5_DRAW_STR

    LD B, 186
    LD C, 152
    LD D, 62
    LD E, 1
    LD A, 14
    CALL SC5_FILL_RECT
    LD HL, STR_T_CTRL
    LD B, 186
    LD C, 157
    LD A, 12
    CALL SC5_DRAW_STR
    LD HL, STR_K1
    LD B, 186
    LD C, 166
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_K2
    LD B, 186
    LD C, 174
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_K3
    LD B, 186
    LD C, 182
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_K4
    LD B, 186
    LD C, 190
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_K5
    LD B, 186
    LD C, 198
    LD A, 15
    CALL SC5_DRAW_STR

    CALL TITLE_DRAW_MENU_ONLY
    RET

TITLE_DRAW_MENU_ONLY:
    LD B, 4
    LD C, 79
    LD D, 68
    LD E, 38
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 4
    LD C, 132
    LD D, 68
    LD E, 39
    LD A, 2
    CALL SC5_FILL_RECT

    LD HL, STR_M_MARA
    LD B, 14
    LD C, 80
    LD A, 11
    CALL SC5_DRAW_STR
    LD HL, STR_M_40L
    LD B, 14
    LD C, 89
    LD A, 11
    CALL SC5_DRAW_STR
    LD HL, STR_M_ULT
    LD B, 14
    LD C, 98
    LD A, 11
    CALL SC5_DRAW_STR
    LD HL, STR_M_VS
    LD B, 14
    LD C, 107
    LD A, 8                 ; Bright Orange highlight for VS CPU!
    CALL SC5_DRAW_STR

    LD A, (CFG_DAS_OPT)
    OR A
    LD HL, STR_O_DAS_S
    JR Z, .td_d
    LD HL, STR_O_DAS_F
.td_d:
    LD B, 14
    LD C, 133
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (CFG_GHOST)
    OR A
    LD HL, STR_O_GH_ON
    JR NZ, .td_g
    LD HL, STR_O_GH_OF
.td_g:
    LD B, 14
    LD C, 142
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (CFG_BGM)
    OR A
    JR Z, .td_ba
    CP 1
    JR Z, .td_bb
    CP 2
    JR Z, .td_bc
    LD HL, STR_O_BGM_O
    JR .td_bd
.td_ba: LD HL, STR_O_BGM_A
    JR .td_bd
.td_bb: LD HL, STR_O_BGM_B
    JR .td_bd
.td_bc: LD HL, STR_O_BGM_C
.td_bd:
    LD B, 14
    LD C, 151
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (CFG_CPU_LV)
    OR A
    JR Z, .td_ce
    CP 1
    JR Z, .td_cn
    LD HL, STR_O_CPU_H
    JR .td_cd
.td_ce: LD HL, STR_O_CPU_E
    JR .td_cd
.td_cn: LD HL, STR_O_CPU_N
.td_cd:
    LD B, 14
    LD C, 160
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (MENU_CUR)
    LD E, A
    LD D, 0
    LD HL, MENU_CUR_Y
    ADD HL, DE
    LD C, (HL)
    LD B, 6
    LD HL, STR_CUR
    LD A, 15
    CALL SC5_DRAW_STR
    RET

MENU_CUR_Y:
    DB 80, 89, 98, 107, 133, 142, 151, 160

TITLE_UPDATE:
    LD HL, V_KEY_U
    CALL CHECK_EDGE
    JR Z, .tu_dn
    LD A, (MENU_CUR)
    OR A
    JR NZ, .tu_u1
    LD A, 8
.tu_u1:
    DEC A
    LD (MENU_CUR), A
    CP 4
    JR NC, .tu_u2
    LD (CFG_MODE), A
.tu_u2:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET
.tu_dn:
    LD HL, V_KEY_D
    CALL CHECK_EDGE
    JR Z, .tu_lr
    LD A, (MENU_CUR)
    INC A
    CP 8
    JR C, .tu_d1
    XOR A
.tu_d1:
    LD (MENU_CUR), A
    CP 4
    JR NC, .tu_d2
    LD (CFG_MODE), A
.tu_d2:
    LD A, 1
    LD (HUD_DIRTY), A
    CALL PLAY_SFX
    RET
.tu_lr:
    LD HL, V_KEY_L
    CALL CHECK_EDGE
    JR NZ, .tu_tog_l
    LD HL, V_KEY_R
    CALL CHECK_EDGE
    JR Z, .tu_st
.tu_tog_r:
    LD A, (MENU_CUR)
    CP 4
    JR Z, .tog_das
    CP 5
    JR Z, .tog_gh
    CP 6
    JR Z, .tog_bgm_r
    CP 7
    JR Z, .tog_cpu_r
    RET
.tu_tog_l:
    LD A, (MENU_CUR)
    CP 4
    JR Z, .tog_das
    CP 5
    JR Z, .tog_gh
    CP 6
    JR Z, .tog_bgm_l
    CP 7
    JR Z, .tog_cpu_l
    RET
.tog_das:
    LD A, (CFG_DAS_OPT)
    XOR 1
    LD (CFG_DAS_OPT), A
    JR .tog_fin
.tog_gh:
    LD A, (CFG_GHOST)
    XOR 1
    LD (CFG_GHOST), A
    JR .tog_fin
.tog_bgm_r:
    LD A, (CFG_BGM)
    INC A
    AND 3
    LD (CFG_BGM), A
    JR .tog_fin
.tog_bgm_l:
    LD A, (CFG_BGM)
    DEC A
    AND 3
    LD (CFG_BGM), A
    JR .tog_fin
.tog_cpu_r:
    LD A, (CFG_CPU_LV)
    INC A
    CP 3
    JR C, .tcr_ok
    XOR A
.tcr_ok:
    LD (CFG_CPU_LV), A
    JR .tog_fin
.tog_cpu_l:
    LD A, (CFG_CPU_LV)
    OR A
    JR NZ, .tcl_ok
    LD A, 3
.tcl_ok:
    DEC A
    LD (CFG_CPU_LV), A
.tog_fin:
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET
.tu_st:
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR NZ, .tu_act
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR NZ, .tu_act
    LD HL, V_KEY_CW
    CALL CHECK_EDGE
    RET Z
.tu_act:
    LD A, (MENU_CUR)
    CP 4
    JR Z, .tog_das
    CP 5
    JR Z, .tog_gh
    CP 6
    JR Z, .tog_bgm_r
    CP 7
    JR Z, .tog_cpu_r
    LD (CFG_MODE), A
    CALL TET_START_GAME
    RET

; ============================================================================
; START GAME & DUAL-LAYOUT SCREEN INIT (Solo 10x10px vs VS CPU Plan B 8x8px)
; ============================================================================
TET_START_GAME:
    LD A, (V_RNG)
    PUSH AF
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00B8
    LD (HL), 0
    LDIR
    LD HL, VS_BASE
    LD DE, VS_BASE + 1
    LD BC, $004F
    LD (HL), 0
    LDIR
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    LD HL, CPU_BOARD
    LD DE, CPU_BOARD + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    POP AF
    OR A
    JR NZ, .rng_ok
    LD A, $53
.rng_ok:
    LD (V_RNG), A

    LD A, (CFG_DAS_OPT)
    OR A
    JR NZ, .das_fast
    LD A, 9
    LD (CFG_DAS), A
    LD A, 2
    LD (CFG_ARR), A
    JR .das_set
.das_fast:
    LD A, 7
    LD (CFG_DAS), A
    LD A, 1
    LD (CFG_ARR), A
.das_set:
    LD A, 1
    LD (G_STATE), A
    LD (G_LEVEL), A
    CALL TET_SYNC_DROP_SPD
    LD A, $FF
    LD (P_HOLD), A
    LD (G_REN), A
    LD (CPU_REN), A

    LD A, (CFG_MODE)
    CP 2
    JR NZ, .tm_up
    LD A, 2
    LD (G_MIN), A
    XOR A
    LD (G_SEC), A
    LD (G_SEC_F), A
.tm_up:
    CALL BAG_INIT
    CALL TET_SPAWN_NEXT

    LD A, (CFG_MODE)
    CP 3
    JR NZ, .init_solo
    CALL CPU_INIT_MATCH
    CALL SC5_INIT_VS_SCREEN
    JR .after_scr
.init_solo:
    CALL SC5_INIT_PLAY_SCREEN
.after_scr:
    CALL DEBOUNCE_ALL_KEYS

    LD A, (CFG_MODE)
    OR A
    JR Z, .lb_m
    CP 1
    JR Z, .lb_s
    CP 2
    JR Z, .lb_u
    LD HL, MSG_M_VS
    JR .lb_go
.lb_m: LD HL, MSG_M_MARA
    JR .lb_go
.lb_s: LD HL, MSG_M_40L
    JR .lb_go
.lb_u: LD HL, MSG_M_ULT
.lb_go:
    CALL TET_LOG_PUSH
    LD HL, MSG_B2
    CALL TET_LOG_PUSH
    LD HL, MSG_B3
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX
    RET

; --- SOLO PLAY SCREEN (10x10px = 100x200px Well) ---
SC5_INIT_PLAY_SCREEN:
    LD B, 0
    LD C, 0
    LD D, 128
    LD E, 212
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 128
    LD C, 0
    LD D, 128
    LD E, 212
    LD A, 2
    CALL SC5_FILL_RECT

    LD B, 78
    LD C, 6
    LD D, 100
    LD E, 200
    LD A, 1
    CALL SC5_FILL_RECT
    LD B, 78
    LD C, 6
    LD D, 100
    LD E, 200
    CALL SC5_DRAW_BEZEL_ANY

    LD HL, RAM_DISP_PRV
    LD DE, RAM_DISP_PRV + 1
    LD BC, 199
    LD (HL), 0
    LDIR

    LD A, (CFG_MODE)
    OR A
    JR Z, .hd_m
    CP 1
    JR Z, .hd_s
    LD HL, STR_M_ULT
    JR .hd_d
.hd_m: LD HL, STR_M_MARA
    JR .hd_d
.hd_s: LD HL, STR_M_40L
.hd_d:
    LD B, 6
    LD C, 8
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_HOLD
    LD B, 24
    LD C, 20
    LD A, 11
    CALL SC5_DRAW_STR

    LD B, 6
    LD C, 60
    LD D, 62
    LD E, 1
    LD A, 12
    CALL SC5_FILL_RECT
    LD B, 6
    LD C, 186
    LD D, 62
    LD E, 1
    LD A, 12
    CALL SC5_FILL_RECT

    LD HL, STR_SCORE
    LD B, 6
    LD C, 68
    LD A, 12
    CALL SC5_DRAW_STR
    LD A, (CFG_MODE)
    CP 1
    LD HL, STR_LINES
    JR NZ, .hd_l
    LD HL, STR_LEFT
.hd_l:
    LD B, 6
    LD C, 94
    LD A, 12
    CALL SC5_DRAW_STR
    LD HL, STR_LEVEL
    LD B, 6
    LD C, 120
    LD A, 12
    CALL SC5_DRAW_STR
    LD HL, STR_TIME
    LD B, 6
    LD C, 146
    LD A, 12
    CALL SC5_DRAW_STR
    LD HL, STR_ESC_P
    LD B, 6
    LD C, 194
    LD A, 14
    CALL SC5_DRAW_STR

    LD HL, STR_BADGE
    LD B, 188
    LD C, 8
    LD A, 12
    CALL SC5_DRAW_STR
    LD HL, STR_NEXT
    LD B, 208
    LD C, 20
    LD A, 11
    CALL SC5_DRAW_STR
    LD B, 188
    LD C, 126
    LD D, 62
    LD E, 1
    LD A, 12
    CALL SC5_FILL_RECT
    LD HL, STR_LOGHDR
    LD B, 188
    LD C, 134
    LD A, 12
    CALL SC5_DRAW_STR

    CALL SC5_DRAW_HOLD_AND_NEXT
    CALL SC5_DRAW_HUD_STATS
    CALL SC5_RENDER_WELL_DIFF
    RET

; --- VS CPU PLAY SCREEN (Plan B: Dual 8x8px = 80x160px Wells + 64px Center HUD!) ---
SC5_INIT_VS_SCREEN:
    LD B, 0
    LD C, 0
    LD D, 128
    LD E, 212
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 128
    LD C, 0
    LD D, 128
    LD E, 212
    LD A, 2
    CALL SC5_FILL_RECT

    ; Left 1P Well (x=12..91, y=28..187 = 80x160px)
    LD B, 12
    LD C, 28
    LD D, 80
    LD E, 160
    LD A, 1
    CALL SC5_FILL_RECT
    LD B, 12
    LD C, 28
    LD D, 80
    LD E, 160
    CALL SC5_DRAW_BEZEL_ANY

    ; Right CPU Well (x=164..243, y=28..187 = 80x160px)
    LD B, 164
    LD C, 28
    LD D, 80
    LD E, 160
    LD A, 1
    CALL SC5_FILL_RECT
    LD B, 164
    LD C, 28
    LD D, 80
    LD E, 160
    CALL SC5_DRAW_BEZEL_ANY

    ; Invalidate both differential caches
    LD HL, RAM_DISP_PRV
    LD DE, RAM_DISP_PRV + 1
    LD BC, 199
    LD (HL), 0
    LDIR
    LD HL, CPU_DISP_PRV
    LD DE, CPU_DISP_PRV + 1
    LD BC, 199
    LD (HL), 0
    LDIR

    ; Headers
    LD HL, STR_VS_1P
    LD B, 14
    LD C, 14
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_M_VS
    LD B, 111
    LD C, 6
    LD A, 12
    CALL SC5_DRAW_STR

    LD A, (CFG_CPU_LV)
    OR A
    JR Z, .vch_e
    CP 1
    JR Z, .vch_n
    LD HL, STR_O_CPU_H
    JR .vch_d
.vch_e: LD HL, STR_O_CPU_E
    JR .vch_d
.vch_n: LD HL, STR_O_CPU_N
.vch_d:
    LD B, 164
    LD C, 14
    LD A, 8
    CALL SC5_DRAW_STR

    ; Center Column Labels (HOLD + NEXT 1..3 + Divider)
    LD HL, STR_HOLD
    LD B, 117
    LD C, 26
    LD A, 11
    CALL SC5_DRAW_STR
    LD HL, STR_NEXT
    LD B, 117
    LD C, 61
    LD A, 11
    CALL SC5_DRAW_STR
    LD B, 100
    LD C, 153
    LD D, 56
    LD E, 1
    LD A, 12
    CALL SC5_FILL_RECT

    ; Bottom hints
    LD HL, STR_ESC_P
    LD B, 12
    LD C, 198
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, STR_VS_HINT
    LD B, 164
    LD C, 198
    LD A, 14
    CALL SC5_DRAW_STR

    CALL SC5_DRAW_HOLD_AND_NEXT
    CALL SC5_DRAW_HUD_STATS
    CALL SC5_DRAW_GARB_BARS
    CALL SC5_RENDER_WELL_DIFF
    CALL SC5_RENDER_CPU_WELL_DIFF
    RET

; Draw Red Incoming Garbage Warning Bars (1P at x=4..7, CPU at x=248..251, y=28..187)
SC5_DRAW_GARB_BARS:
    ; Clear both bar tracks to Dark Navy (col 6)
    LD B, 4
    LD C, 28
    LD D, 4
    LD E, 160
    LD A, 6
    CALL SC5_FILL_RECT
    LD B, 248
    LD C, 28
    LD D, 4
    LD E, 160
    LD A, 6
    CALL SC5_FILL_RECT

    ; 1P bar (8px per queued line, growing UP from y=188)
    LD A, (P1_GARB_Q)
    OR A
    JR Z, .gb_cpu
    CP 20
    JR C, .gb_p1c
    LD A, 20
.gb_p1c:
    ADD A, A
    ADD A, A
    ADD A, A                ; height = q * 8
    LD E, A
    LD A, 188
    SUB E
    LD C, A
    LD B, 4
    LD D, 4
    LD A, 9                 ; Bright Red
    CALL SC5_FILL_RECT

.gb_cpu:
    LD A, (CPU_GARB_Q)
    OR A
    RET Z
    CP 20
    JR C, .gb_c1c
    LD A, 20
.gb_c1c:
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, 188
    SUB E
    LD C, A
    LD B, 248
    LD D, 4
    LD A, 9
    CALL SC5_FILL_RECT
    RET

; ============================================================================
; HUD, LOG, HOLD/NEXT WINDOWS & DIFFERENTIAL WELL RENDERERS
; ============================================================================
SC5_DRAW_HUD_STATS:
    LD A, (CFG_MODE)
    CP 3
    JP Z, SC5_DRAW_VS_HUD

    ; Solo HUD
    LD B, 6
    LD C, 77
    LD D, 62
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 6
    LD C, 103
    LD D, 62
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 6
    LD C, 129
    LD D, 62
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 6
    LD C, 155
    LD D, 62
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT
    LD B, 6
    LD C, 171
    LD D, 62
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT

    LD HL, G_SCORE
    CALL FMT_DEC7_AT_HL
    LD HL, NUM_STR
    LD B, 8
    LD C, 78
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (CFG_MODE)
    CP 1
    JR NZ, .dr_ln_n
    LD A, (G_LINES)
    CP 40
    JR C, .dr_ln_r
    LD A, 40
.dr_ln_r:
    LD B, A
    LD A, 40
    SUB B
    LD L, A
    LD H, 0
    JR .dr_ln_go
.dr_ln_n:
    LD HL, (G_LINES)
.dr_ln_go:
    CALL FMT_DEC3_16B
    LD HL, NUM_STR
    LD B, 10
    LD C, 104
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (G_LEVEL)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 10
    LD C, 130
    LD A, 11
    CALL SC5_DRAW_STR
    LD A, (G_DROP_SPD)
    OR A
    JR NZ, .no_20g
    LD HL, STR_20G
    LD B, 30
    LD C, 130
    LD A, 9
    CALL SC5_DRAW_STR
.no_20g:
    LD A, (G_MIN)
    LD B, A
    LD A, (G_SEC)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
    LD B, 10
    LD C, 156
    LD A, 11
    CALL SC5_DRAW_STR

    LD A, (G_B2B)
    OR A
    JR Z, .chk_ren_b
    LD HL, STR_B2B_TAG
    LD B, 6
    LD C, 172
    LD A, 3
    CALL SC5_DRAW_STR
.chk_ren_b:
    LD A, (G_REN)
    CP $FF
    RET Z
    OR A
    RET Z
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 30
    LD C, 172
    LD A, 3
    CALL SC5_DRAW_STR
    LD HL, STR_REN_TAG
    LD B, 44
    LD C, 172
    LD A, 3
    CALL SC5_DRAW_STR
    RET

SC5_DRAW_VS_HUD:
    ; Win counter (x=108..148, y=15..23)
    LD B, 106
    LD C, 15
    LD D, 44
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT
    CALL FMT_VS_SCORE
    LD HL, TIME_STR
    LD B, 112
    LD C, 16
    LD A, 11
    CALL SC5_DRAW_STR

    ; Match Timer (x=104..152, y=157..165)
    LD B, 104
    LD C, 157
    LD D, 48
    LD E, 8
    LD A, 2
    CALL SC5_FILL_RECT
    LD A, (G_MIN)
    LD B, A
    LD A, (G_SEC)
    LD C, A
    CALL FMT_TIME_BC
    LD HL, TIME_STR
    LD B, 114
    LD C, 158
    LD A, 11
    CALL SC5_DRAW_STR
    RET

TET_LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD A, (CFG_MODE)
    CP 3
    JR Z, .log_vs
    ; Solo log (right panel)
    LD B, 184
    LD C, 146
    LD D, 70
    LD E, 50
    LD A, 2
    CALL SC5_FILL_RECT
    LD HL, LOG_BUF_0
    LD B, 186
    LD C, 148
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 186
    LD C, 162
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 186
    LD C, 176
    LD A, 15
    CALL SC5_DRAW_STR
    RET
.log_vs:
    ; VS compact log (center bottom, x=98..157, y=168..194)
    LD B, 98
    LD C, 168
    LD D, 60
    LD E, 26
    LD A, 2
    CALL SC5_FILL_RECT
    LD HL, LOG_BUF_1
    LD B, 99
    LD C, 170
    LD A, 14
    CALL SC5_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 99
    LD C, 181
    LD A, 15
    CALL SC5_DRAW_STR
    RET

SC5_DRAW_HOLD_AND_NEXT:
    LD A, (CFG_MODE)
    CP 3
    JR Z, .vs_boxes
    ; Solo positions: HOLD=(12,28), NEXT=(196, 28/60/92)
    LD B, 12
    LD C, 28
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (P_HOLD)
    CP $FF
    JR Z, .solo_nx
    LD B, A
    LD A, (P_HOLD_USED)
    LD C, A
    LD A, B
    LD D, 12
    LD E, 28
    CALL SC5_STAMP_MINI
.solo_nx:
    LD B, 196
    LD C, 28
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (BAG_IDX)
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 196
    LD E, 28
    CALL SC5_STAMP_MINI

    LD B, 196
    LD C, 60
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (BAG_IDX)
    INC A
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 196
    LD E, 60
    CALL SC5_STAMP_MINI

    LD B, 196
    LD C, 92
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (BAG_IDX)
    ADD A, 2
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 196
    LD E, 92
    CALL SC5_STAMP_MINI
    RET

.vs_boxes:
    ; VS Center Column positions: HOLD=(104,34), NEXT=(104, 69/97/125)
    LD B, 104
    LD C, 34
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (P_HOLD)
    CP $FF
    JR Z, .vs_nx
    LD B, A
    LD A, (P_HOLD_USED)
    LD C, A
    LD A, B
    LD D, 104
    LD E, 34
    CALL SC5_STAMP_MINI
.vs_nx:
    LD B, 104
    LD C, 69
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (BAG_IDX)
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 104
    LD E, 69
    CALL SC5_STAMP_MINI

    LD B, 104
    LD C, 97
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (BAG_IDX)
    INC A
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 104
    LD E, 97
    CALL SC5_STAMP_MINI

    LD B, 104
    LD C, 125
    LD D, 48
    LD E, 24
    LD A, 1
    CALL SC5_FILL_RECT
    LD A, (BAG_IDX)
    ADD A, 2
    CALL GET_BAG_PEEK
    LD C, 0
    LD D, 104
    LD E, 125
    CALL SC5_STAMP_MINI
    RET

SC5_STAMP_MINI:
    LD (TMP_0), A
    LD A, C
    OR A
    JR Z, .sm_norm
    LD A, 10                ; idx 10 = Dimmed Gray in sc5_blocks8_v3b.bin!
    JR .sm_col_ok
.sm_norm:
    LD A, (TMP_0)
    INC A
.sm_col_ok:
    LD (TMP_1), A
    LD A, (TMP_0)
    OR A
    JR Z, .off_i
    CP 1
    JR Z, .off_o
    LD A, D
    ADD A, 12
    LD (TMP_2), A
    LD A, E
    ADD A, 4
    LD (TMP_3), A
    JR .sm_go
.off_i:
    LD A, D
    ADD A, 8
    LD (TMP_2), A
    LD A, E
    LD (TMP_3), A
    JR .sm_go
.off_o:
    LD A, D
    ADD A, 8
    LD (TMP_2), A
    LD A, E
    ADD A, 4
    LD (TMP_3), A
.sm_go:
    LD A, (TMP_0)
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
    LD B, 4
.sm_lp:
    PUSH BC
    LD A, (IX+0)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, TMP_2
    ADD A, (HL)
    LD B, A
    LD A, (IX+1)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, TMP_3
    ADD A, (HL)
    LD C, A
    LD A, (TMP_1)
    CALL SC5_BLIT_BLK8
    INC IX
    INC IX
    POP BC
    DJNZ .sm_lp
    RET

; Differential 1P Well Renderer (10x10 in Solo, 8x8 at x=12,y=28 in VS CPU!)
SC5_RENDER_WELL_DIFF:
    LD HL, RAM_BOARD + 40
    LD DE, RAM_DISP_CUR
    LD BC, 200
    LDIR

    LD A, (G_CLR_TMR)
    OR A
    JR Z, .no_fl_ov
    AND 2
    LD C, 9
    JR NZ, .fl_col
    LD C, 0
.fl_col:
    LD A, (CLR_CNT)
    LD B, A
    LD IX, CLR_ROWS
.fl_lp:
    PUSH BC
    LD A, (IX+0)
    SUB 4
    JR C, .fl_sk
    CP 20
    JR NC, .fl_sk
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, RAM_DISP_CUR
    ADD HL, DE
    LD B, 10
.fl_c:
    LD (HL), C
    INC HL
    DJNZ .fl_c
.fl_sk:
    INC IX
    POP BC
    DJNZ .fl_lp
    JR .diff_blit

.no_fl_ov:
    LD A, (G_STATE)
    CP 1
    JR NZ, .diff_blit
    LD A, (G_ARE_TMR)
    OR A
    JR NZ, .diff_blit

    LD A, (CFG_GHOST)
    OR A
    JR Z, .no_ghost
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
    LD A, (P_GHOST_Y)
    LD (TMP_4), A
    LD A, 8
    CALL SC5_STAMP_CUR
.no_ghost:
    LD A, (P_Y)
    LD (TMP_4), A
    LD A, (P_TYPE)
    INC A
    LD B, A
    LD A, (G_LOCK_ON)
    OR A
    JR Z, .act_norm
    LD A, (G_LOCK_TMR)
    CP 18
    JR C, .act_norm
    LD A, (V_FRAME)
    AND 2
    JR Z, .act_norm
    LD B, 9
.act_norm:
    LD A, B
    CALL SC5_STAMP_CUR

.diff_blit:
    LD A, (CFG_MODE)
    CP 3
    JR Z, .diff_vs_1p
    ; Solo 10x10 blit at (78, 6)
    LD HL, RAM_DISP_CUR
    LD DE, RAM_DISP_PRV
    LD C, 6
    LD A, 20
    LD (TMP_5), A
.db_r:
    LD B, 78
    LD A, 10
    LD (TMP_6), A
.db_c:
    LD A, (DE)
    CP (HL)
    JR Z, .db_same
    LD A, (HL)
    LD (DE), A
    PUSH HL
    PUSH DE
    PUSH BC
    CALL SC5_BLIT_BLK10
    POP BC
    POP DE
    POP HL
.db_same:
    INC HL
    INC DE
    LD A, B
    ADD A, 10
    LD B, A
    LD A, (TMP_6)
    DEC A
    LD (TMP_6), A
    JR NZ, .db_c
    LD A, C
    ADD A, 10
    LD C, A
    LD A, (TMP_5)
    DEC A
    LD (TMP_5), A
    JR NZ, .db_r
    RET

.diff_vs_1p:
    ; VS 1P 8x8 blit at (12, 28)
    LD HL, RAM_DISP_CUR
    LD DE, RAM_DISP_PRV
    LD B, 12
    JP SC5_DIFF_BLIT_8X8

; Differential CPU Well Renderer (8x8 at x=164, y=28)
SC5_RENDER_CPU_WELL_DIFF:
    LD HL, CPU_BOARD + 40
    LD DE, CPU_DISP_CUR
    LD BC, 200
    LDIR

    LD A, (CPU_CLR_TMR)
    OR A
    JR Z, .c_no_fl
    AND 2
    LD C, 9
    JR NZ, .c_flc
    LD C, 0
.c_flc:
    LD A, (CPU_CLR_CNT)
    LD B, A
    LD IX, CPU_CLR_ROWS
.c_fllp:
    PUSH BC
    LD A, (IX+0)
    SUB 4
    JR C, .c_flsk
    CP 20
    JR NC, .c_flsk
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, CPU_DISP_CUR
    ADD HL, DE
    LD B, 10
.c_flcc:
    LD (HL), C
    INC HL
    DJNZ .c_flcc
.c_flsk:
    INC IX
    POP BC
    DJNZ .c_fllp
    JR .c_blit

.c_no_fl:
    LD A, (G_STATE)
    CP 1
    JR NZ, .c_blit
    LD A, (CPU_ARE_TMR)
    OR A
    JR NZ, .c_blit
    ; Stamp active CPU piece onto CPU_DISP_CUR
    LD A, (CPU_TYPE)
    INC A
    LD (TMP_0), A
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.cst_lp:
    LD A, (CPU_Y)
    ADD A, (IX+1)
    SUB 4
    JR C, .cst_n
    CP 20
    JR NC, .cst_n
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD HL, CPU_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD E, A
    LD D, 0
    LD HL, CPU_DISP_CUR
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
.cst_n:
    INC IX
    INC IX
    DJNZ .cst_lp

.c_blit:
    LD HL, CPU_DISP_CUR
    LD DE, CPU_DISP_PRV
    LD B, 164
    ; fall through to SC5_DIFF_BLIT_8X8

; Generic 8x8 differential well blitter: HL=cur, DE=prv, B=start_x (12 or 164), start_y=28
SC5_DIFF_BLIT_8X8:
    LD A, B
    LD (TMP_7), A
    LD C, 28
    LD A, 20
    LD (TMP_5), A
.d8_r:
    LD A, (TMP_7)
    LD B, A
    LD A, 10
    LD (TMP_6), A
.d8_c:
    LD A, (DE)
    CP (HL)
    JR Z, .d8_same
    LD A, (HL)
    LD (DE), A
    PUSH HL
    PUSH DE
    PUSH BC
    CALL SC5_BLIT_BLK8
    POP BC
    POP DE
    POP HL
.d8_same:
    INC HL
    INC DE
    LD A, B
    ADD A, 8
    LD B, A
    LD A, (TMP_6)
    DEC A
    LD (TMP_6), A
    JR NZ, .d8_c
    LD A, C
    ADD A, 8
    LD C, A
    LD A, (TMP_5)
    DEC A
    LD (TMP_5), A
    JR NZ, .d8_r
    RET

SC5_STAMP_CUR:
    LD (TMP_0), A
    CALL GET_SHAPE_IX
    LD B, 4
.sc_lp:
    LD A, (TMP_4)
    ADD A, (IX+1)
    SUB 4
    JR C, .sc_n
    CP 20
    JR NC, .sc_n
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD HL, P_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD E, A
    LD D, 0
    LD HL, RAM_DISP_CUR
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
.sc_n:
    INC IX
    INC IX
    DJNZ .sc_lp
    RET

; ============================================================================
; VS CPU ENGINE: FRAME-DISTRIBUTED Z80 AI + GARBAGE CANCELING & RISING
; ============================================================================
CPU_INIT_MATCH:
    CALL CPU_BAG_REFILL
    XOR A
    LD (CPU_BAG_IDX), A
    CALL CPU_SPAWN_NEXT
    RET

CPU_BAG_REFILL:
    LD HL, CPU_BAG
    XOR A
    LD B, 7
.cbr_f:
    LD (HL), A
    INC HL
    INC A
    DJNZ .cbr_f
    LD B, 6
.cbr_sh:
    PUSH BC
    CALL NEXT_RNG
    LD C, B
    INC C
.cbr_mod:
    CP C
    JR C, .cbr_md
    SUB C
    JR .cbr_mod
.cbr_md:
    LD E, A
    LD D, 0
    LD HL, CPU_BAG
    ADD HL, DE
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, CPU_BAG
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD C, A
    LD A, (DE)
    LD (HL), A
    LD A, C
    LD (DE), A
    POP BC
    DJNZ .cbr_sh
    RET

CPU_SPAWN_NEXT:
    LD A, (CPU_BAG_IDX)
    LD E, A
    LD D, 0
    LD HL, CPU_BAG
    ADD HL, DE
    LD A, (HL)
    LD (CPU_TYPE), A
    LD A, (CPU_BAG_IDX)
    INC A
    CP 7
    JR C, .csn_ok
    CALL CPU_BAG_REFILL
    XOR A
.csn_ok:
    LD (CPU_BAG_IDX), A
    XOR A
    LD (CPU_ROT), A
    LD (AI_STATE), A        ; Start AI search for new piece
    LD A, 3
    LD (CPU_X), A
    LD A, 4
    LD (CPU_Y), A
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    LD D, 3
    LD E, 4
    CALL CPU_CHECK_FIT_BADE
    JR Z, .csn_fit
    ; CPU Topped Out -> 1P WINS!
    LD A, 3
    CALL TRIGGER_RESULT
    RET
.csn_fit:
    LD A, 1
    LD (CPU_DIRTY), A
    RET

; Check if piece (B=type, A=rot) fits on CPU_BOARD at (D=x, E=y). Returns Z if fits!
CPU_CHECK_FIT_BADE:
    PUSH DE
    CALL GET_SHAPE_IX_BA
    POP DE
    LD B, 4
.ccf_lp:
    LD A, D
    ADD A, (IX+0)
    CP 10
    JR NC, .ccf_no
    LD C, A
    LD A, E
    ADD A, (IX+1)
    CP 24
    JR NC, .ccf_no
    ADD A, A
    LD H, A
    ADD A, A
    ADD A, A
    ADD A, H
    ADD A, C
    LD L, A
    LD H, CPU_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .ccf_no
    INC IX
    INC IX
    DJNZ .ccf_lp
    XOR A
    RET
.ccf_no:
    OR 1
    RET

; Main per-frame CPU update (frame-distributed AI -> 60fps smooth!)
CPU_UPDATE:
    LD A, (CPU_CLR_TMR)
    OR A
    JR Z, .cu_no_clr
    DEC A
    LD (CPU_CLR_TMR), A
    JR Z, .cu_fin_clr
    AND 1
    RET NZ
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.cu_fin_clr:
    CALL CPU_FINISH_LINE_CLEAR
    RET
.cu_no_clr:
    LD A, (CPU_ARE_TMR)
    OR A
    JR Z, .cu_no_are
    DEC A
    LD (CPU_ARE_TMR), A
    RET NZ
    CALL CPU_SPAWN_NEXT
    RET
.cu_no_are:
    LD A, (AI_STATE)
    OR A
    JR Z, .ai_init
    CP 1
    JR Z, .ai_search
    JP .ai_move

.ai_init:
    XOR A
    LD (AI_TRY_ROT), A
    LD (AI_VALID), A
    LD A, $FE               ; start X = -2
    LD (AI_TRY_X), A
    LD HL, $8000            ; -32768 min signed score
    LD (AI_BEST_SC), HL
    LD A, 1
    LD (AI_STATE), A
    RET

.ai_search:
    ; Evaluate 2 candidate placements per frame (zero frame drops!)
    LD B, 2
.ais_lp:
    PUSH BC
    CALL AI_EVAL_ONE
    ; Advance (AI_TRY_X, AI_TRY_ROT)
    LD A, (AI_TRY_X)
    INC A
    LD (AI_TRY_X), A
    CP 10                   ; -2..9 (signed: $FE,$FF,0..9 -> stops at 10)
    JR NZ, .ais_next
    LD A, $FE
    LD (AI_TRY_X), A
    LD A, (AI_TRY_ROT)
    INC A
    LD (AI_TRY_ROT), A
    CP 4
    JR C, .ais_next
    ; Search finished!
    POP BC
    LD A, (AI_VALID)
    OR A
    JR NZ, .ais_go
    ; Fallback: keep current X/rot
    LD A, (CPU_ROT)
    LD (AI_BEST_ROT), A
    LD A, (CPU_X)
    LD (AI_BEST_X), A
.ais_go:
    LD A, 2
    LD (AI_STATE), A
    ; Initial think pause before moving (EASY=14F, NORM=6F, HARD=1F)
    LD A, (CFG_CPU_LV)
    OR A
    LD A, 14
    JR Z, .ais_tm
    LD A, (CFG_CPU_LV)
    CP 1
    LD A, 6
    JR Z, .ais_tm
    LD A, 1
.ais_tm:
    LD (AI_MOVE_TMR), A
    RET
.ais_next:
    POP BC
    DJNZ .ais_lp
    RET

.ai_move:
    LD A, (AI_MOVE_TMR)
    OR A
    JR Z, .aim_act
    DEC A
    LD (AI_MOVE_TMR), A
    RET
.aim_act:
    ; Reload step delay: EASY=8F, NORM=3F, HARD=1F
    LD A, (CFG_CPU_LV)
    OR A
    LD A, 8
    JR Z, .aim_st
    LD A, (CFG_CPU_LV)
    CP 1
    LD A, 3
    JR Z, .aim_st
    LD A, 1
.aim_st:
    LD (AI_MOVE_TMR), A

    ; Step 1: Rotate toward AI_BEST_ROT
    LD A, (CPU_ROT)
    LD HL, AI_BEST_ROT
    CP (HL)
    JR Z, .aim_x
    LD A, (HL)
    LD (CPU_ROT), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.aim_x:
    ; Step 2: Slide X one cell toward AI_BEST_X
    LD A, (CPU_X)
    LD HL, AI_BEST_X
    CP (HL)
    JR Z, .aim_drop
    ; Signed comparison for X (-2..9)
    SUB (HL)
    JP M, .aim_right
    ; Move left
    LD HL, CPU_X
    DEC (HL)
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.aim_right:
    LD HL, CPU_X
    INC (HL)
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.aim_drop:
    ; Step 3: Drop to landing Y & lock!
    LD A, (CPU_X)
    LD D, A
    LD A, (CPU_Y)
    LD E, A
.aim_dlp:
    INC E
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    PUSH DE
    CALL CPU_CHECK_FIT_BADE
    POP DE
    JR Z, .aim_dlp
    DEC E
    LD A, E
    LD (CPU_Y), A
    CALL CPU_LOCK_AND_CLEAR
    RET

; Evaluate candidate (AI_TRY_ROT, AI_TRY_X) in-place on CPU_BOARD (no 240B copy!)
AI_EVAL_ONE:
    LD A, (AI_TRY_X)
    LD D, A
    LD E, 4
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    PUSH DE
    CALL CPU_CHECK_FIT_BADE
    POP DE
    RET NZ                  ; Doesn't even fit at spawn

    ; Drop down to find landing Y
.aeo_drp:
    INC E
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    PUSH DE
    CALL CPU_CHECK_FIT_BADE
    POP DE
    JR Z, .aeo_drp
    DEC E
    LD A, E
    LD (AI_SIM_Y), A

    ; Temporarily stamp 4 cells onto CPU_BOARD with $7F
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.aeo_st:
    LD A, (AI_SIM_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, AI_TRY_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD L, A
    LD H, CPU_BOARD / 256
    LD (HL), $7F
    INC IX
    INC IX
    DJNZ .aeo_st

    ; 1. Count full rows (rows 4..23) -> AI_LINES
    XOR A
    LD (AI_LINES), A
    LD HL, CPU_BOARD + 40
    LD C, 20
.aeo_flr:
    LD B, 10
    PUSH HL
.aeo_flc:
    LD A, (HL)
    OR A
    JR Z, .aeo_fln
    INC HL
    DJNZ .aeo_flc
    LD A, (AI_LINES)
    INC A
    LD (AI_LINES), A
.aeo_fln:
    POP HL
    LD DE, 10
    ADD HL, DE
    DEC C
    JR NZ, .aeo_flr

    ; 2. Scan 10 columns -> AI_COL_H[0..9], AI_AGGH (16-bit), AI_HOLES
    LD HL, 0
    LD (AI_AGGH), HL
    XOR A
    LD (AI_HOLES), A
    LD C, 0                 ; col 0..9
.aeo_col:
    LD L, C
    LD H, CPU_BOARD / 256
    LD DE, 40
    ADD HL, DE              ; row 4, col C
    LD B, 20                ; rows 4..23
    LD D, 0                 ; seen_block flag (0=no, 1=yes)
    LD E, 0                 ; col height
.aeo_cr:
    LD A, (HL)
    OR A
    JR Z, .aeo_emp
    LD A, D
    OR A
    JR NZ, .aeo_cn
    LD D, 1
    LD E, B                 ; height = remaining rows (20..1)
    JR .aeo_cn
.aeo_emp:
    LD A, D
    OR A
    JR Z, .aeo_cn
    LD A, (AI_HOLES)
    INC A
    LD (AI_HOLES), A
.aeo_cn:
    PUSH DE
    LD DE, 10
    ADD HL, DE
    POP DE
    DJNZ .aeo_cr
    ; Store AI_COL_H[C] = E
    LD HL, AI_COL_H
    LD B, 0
    ADD HL, BC
    LD (HL), E
    ; AI_AGGH += E
    LD HL, (AI_AGGH)
    LD D, 0
    ADD HL, DE
    LD (AI_AGGH), HL
    INC C
    LD A, C
    CP 10
    JR C, .aeo_col

    ; 3. Bumpiness = sum |h[c] - h[c+1]| for c=0..8
    XOR A
    LD (AI_BUMP), A
    LD HL, AI_COL_H
    LD B, 9
.aeo_bm:
    LD A, (HL)
    INC HL
    SUB (HL)
    JR NC, .aeo_bp
    NEG
.aeo_bp:
    LD C, A
    LD A, (AI_BUMP)
    ADD A, C
    LD (AI_BUMP), A
    DJNZ .aeo_bm

    ; Unstamp the 4 temporary cells back to 0!
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (AI_TRY_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.aeo_un:
    LD A, (AI_SIM_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, AI_TRY_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD L, A
    LD H, CPU_BOARD / 256
    LD (HL), 0
    INC IX
    INC IX
    DJNZ .aeo_un

    ; 4. Compute Signed 16-bit Score in HL:
    ;    Score = LineBonus - 4*AggH - 28*Holes - 3*Bump (+ EASY jitter)
    LD A, (AI_LINES)
    OR A
    LD HL, 0
    JR Z, .sc_ln_ok
    LD HL, 120
    CP 1
    JR Z, .sc_ln_1
    LD HL, 260
    CP 2
    JR Z, .sc_ln_ok
    LD HL, 420
    CP 3
    JR Z, .sc_ln_ok
    LD HL, 850              ; Tetris!
    JR .sc_ln_ok
.sc_ln_1:
    ; On HARD, slightly prefer saving for multi-line unless high
    LD A, (CFG_CPU_LV)
    CP 2
    JR NZ, .sc_ln_ok
    LD HL, 55
.sc_ln_ok:
    ; HL -= AggH * 4
    PUSH HL
    LD HL, (AI_AGGH)
    ADD HL, HL
    ADD HL, HL
    EX DE, HL
    POP HL
    OR A
    SBC HL, DE
    ; HL -= Holes * 28
    PUSH HL
    LD A, (AI_HOLES)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL              ; *4
    LD D, H
    LD E, L
    ADD HL, HL              ; *8
    ADD HL, HL              ; *16
    ADD HL, DE              ; *20
    ADD HL, DE              ; *24
    ADD HL, DE              ; *28
    EX DE, HL
    POP HL
    OR A
    SBC HL, DE
    ; HL -= Bump * 3
    LD A, (AI_BUMP)
    LD E, A
    LD D, 0
    OR A
    SBC HL, DE
    OR A
    SBC HL, DE
    OR A
    SBC HL, DE
    ; EASY mode adds small RNG jitter (-32..+31) so EASY feels human & beatable
    LD A, (CFG_CPU_LV)
    OR A
    JR NZ, .sc_cmp
    LD A, (V_RNG)
    AND 63
    SUB 32
    LD E, A
    LD D, 0
    BIT 7, A
    JR Z, .sc_jp
    LD D, $FF
.sc_jp:
    ADD HL, DE

.sc_cmp:
    ; Signed 16-bit compare: if HL > (AI_BEST_SC) -> update best!
    LD DE, (AI_BEST_SC)
    PUSH HL
    OR A
    SBC HL, DE              ; HL - DE
    ; Signed > check: (S ^ V) == 0 and Z == 0; simpler via sign bits!
    POP HL
    CALL CMP_HL_GT_DE_SIGNED
    RET NC
    LD (AI_BEST_SC), HL
    LD A, (AI_TRY_ROT)
    LD (AI_BEST_ROT), A
    LD A, (AI_TRY_X)
    LD (AI_BEST_X), A
    LD A, 1
    LD (AI_VALID), A
    RET

; Signed 16-bit compare: returns Carry SET if HL > DE, Carry CLEAR otherwise
CMP_HL_GT_DE_SIGNED:
    LD A, H
    XOR D
    BIT 7, A
    JR NZ, .diff_sgn
    ; Same sign: unsigned HL > DE iff DE < HL iff (DE - HL) carries
    PUSH HL
    EX DE, HL
    OR A
    SBC HL, DE
    EX DE, HL
    POP HL
    RET
.diff_sgn:
    ; Different sign: HL > DE iff H >= 0 (bit 7 of H == 0)
    BIT 7, H
    JR Z, .yes_gt
    OR A                    ; Clear carry
    RET
.yes_gt:
    SCF
    RET

CPU_LOCK_AND_CLEAR:
    LD A, (CPU_TYPE)
    INC A
    LD (TMP_0), A
    LD A, (CPU_TYPE)
    LD B, A
    LD A, (CPU_ROT)
    CALL GET_SHAPE_IX_BA
    LD B, 4
.clk_lp:
    LD A, (CPU_Y)
    ADD A, (IX+1)
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    LD HL, CPU_X
    ADD A, (HL)
    ADD A, (IX+0)
    LD L, A
    LD H, CPU_BOARD / 256
    LD A, (TMP_0)
    LD (HL), A
    INC IX
    INC IX
    DJNZ .clk_lp

    ; Scan full rows on CPU_BOARD
    XOR A
    LD (CPU_CLR_CNT), A
    LD D, 0
.csf_row:
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, CPU_BOARD / 256
    LD B, 10
.csf_chk:
    LD A, (HL)
    OR A
    JR Z, .csf_nxt
    INC HL
    DJNZ .csf_chk
    LD A, (CPU_CLR_CNT)
    CP 4
    JR NC, .csf_nxt
    LD E, A
    LD HL, CPU_CLR_ROWS
    LD B, 0
    LD C, E
    ADD HL, BC
    LD (HL), D
    INC A
    LD (CPU_CLR_CNT), A
.csf_nxt:
    INC D
    LD A, D
    CP 24
    JR C, .csf_row

    LD A, (CPU_CLR_CNT)
    OR A
    JR NZ, .c_has_clr
    LD A, $FF
    LD (CPU_REN), A
    ; Rise any pending garbage on CPU_BOARD!
    CALL CPU_APPLY_GARBAGE
    LD A, (G_STATE)
    CP 1
    RET NZ
    LD A, 3
    LD (CPU_ARE_TMR), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET
.c_has_clr:
    LD A, 10
    LD (CPU_CLR_TMR), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET

CPU_FINISH_LINE_CLEAR:
    LD A, (CPU_CLR_CNT)
    LD B, A
    LD IX, CPU_CLR_ROWS
.cc_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .cc_top0
    LD E, A
.cc_sh:
    PUSH DE
    LD A, E
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD D, CPU_BOARD / 256
    SUB 10
    LD L, A
    LD H, CPU_BOARD / 256
    LD BC, 10
    LDIR
    POP DE
    DEC E
    JR NZ, .cc_sh
.cc_top0:
    LD HL, CPU_BOARD
    LD B, 10
.cc_z0:
    LD (HL), 0
    INC HL
    DJNZ .cc_z0
    INC IX
    POP BC
    DJNZ .cc_lp

    ; Calculate CPU attack lines (Double=1, Triple=2, Tetris=4 + B2B + REN)
    LD A, (CPU_CLR_CNT)
    CP 1
    LD B, 0
    JR Z, .ca_b2b_brk
    CP 2
    LD B, 1
    JR Z, .ca_b2b_brk
    CP 3
    LD B, 2
    JR Z, .ca_b2b_brk
    LD B, 4
    LD A, (CPU_B2B)
    OR A
    JR Z, .ca_b2b_s
    INC B                   ; B2B Tetris = +5!
.ca_b2b_s:
    LD A, 1
    LD (CPU_B2B), A
    JR .ca_ren
.ca_b2b_brk:
    XOR A
    LD (CPU_B2B), A
.ca_ren:
    LD HL, CPU_REN
    INC (HL)
    LD A, (HL)
    CP 2
    JR C, .ca_send
    INC B
    CP 4
    JR C, .ca_send
    INC B
.ca_send:
    LD A, B
    OR A
    JR Z, .ca_done
    ; Cancel CPU's own incoming garbage first, then send remainder to 1P!
    LD HL, CPU_GARB_Q
    LD C, (HL)
    CP C
    JR C, .ca_part_can
    SUB C
    LD (HL), 0
    LD HL, P1_GARB_Q
    ADD A, (HL)
    CP 20
    JR C, .ca_st_p1
    LD A, 20
.ca_st_p1:
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
    LD HL, MSG_VS_INC
    CALL TET_LOG_PUSH
    JR .ca_done
.ca_part_can:
    LD B, A
    LD A, C
    SUB B
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
.ca_done:
    XOR A
    LD (CPU_CLR_CNT), A
    LD A, 3
    LD (CPU_ARE_TMR), A
    LD A, 1
    LD (CPU_DIRTY), A
    RET

; Send 1P attack (A = attack lines) -> cancel P1_GARB_Q first, send rest to CPU_GARB_Q
VS_P1_SEND_ATTACK:
    OR A
    RET Z
    LD (VS_ATK_TMP), A
    LD HL, P1_GARB_Q
    LD C, (HL)
    OR A
    JR Z, .vp_done
    CP C
    JR C, .vp_only_can
    ; Cancel all P1_GARB_Q and send remainder to CPU!
    SUB C
    LD (HL), 0
    LD B, A                 ; remainder to send
    LD A, C
    OR A
    JR Z, .vp_no_cl
    PUSH BC
    LD HL, MSG_VS_CAN
    CALL TET_LOG_PUSH
    POP BC
.vp_no_cl:
    LD A, B
    OR A
    JR Z, .vp_gdirty
    LD HL, CPU_GARB_Q
    ADD A, (HL)
    CP 20
    JR C, .vp_st_c
    LD A, 20
.vp_st_c:
    LD (HL), A
    LD HL, MSG_VS_SND
    CALL TET_LOG_PUSH
    JR .vp_gdirty
.vp_only_can:
    LD B, A
    LD A, C
    SUB B
    LD (HL), A
    LD HL, MSG_VS_CAN
    CALL TET_LOG_PUSH
.vp_gdirty:
    LD A, 1
    LD (GARB_DIRTY), A
.vp_done:
    RET

; Apply pending garbage to 1P (RAM_BOARD) up to 8 lines per drop
P1_APPLY_GARBAGE:
    LD A, (P1_GARB_Q)
    OR A
    RET Z
    CP 8
    JR C, .p1g_n
    LD A, 8
.p1g_n:
    LD B, A                 ; N lines to rise
    LD HL, P1_GARB_Q
    LD A, (HL)
    SUB B
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
    LD (G_DIRTY), A
    LD H, RAM_BOARD / 256
    CALL BOARD_RISE_GARBAGE
    LD A, 9
    CALL PLAY_SFX
    RET

; Apply pending garbage to CPU (CPU_BOARD) up to 8 lines per drop
CPU_APPLY_GARBAGE:
    LD A, (CPU_GARB_Q)
    OR A
    RET Z
    CP 8
    JR C, .cg_n
    LD A, 8
.cg_n:
    LD B, A
    LD HL, CPU_GARB_Q
    LD A, (HL)
    SUB B
    LD (HL), A
    LD A, 1
    LD (GARB_DIRTY), A
    LD (CPU_DIRTY), A
    LD H, CPU_BOARD / 256
    CALL BOARD_RISE_GARBAGE
    RET

; Rise B lines of 1-hole gray garbage (tile 11) on board at page H (RAM_BOARD/256 or CPU_BOARD/256)
BOARD_RISE_GARBAGE:
    PUSH HL
    PUSH BC
    ; Pick random hole column 0..9
    CALL NEXT_RNG
.brg_m:
    CP 10
    JR C, .brg_mok
    SUB 10
    JR .brg_m
.brg_mok:
    LD (TMP_7), A           ; hole col
    POP BC
    POP HL
.brg_lp:
    PUSH BC
    PUSH HL
    ; Shift rows 1..23 up to rows 0..22 (230 bytes)
    LD D, H
    LD E, 0
    LD L, 10
    LD BC, 230
    LDIR
    ; Fill bottom row 23 (offset 230..239) with 11 (Garbage), except hole col = 0
    POP HL
    PUSH HL
    LD L, 230
    LD B, 10
    LD C, 0
.brg_fill:
    LD A, (TMP_7)
    CP C
    LD A, 11                ; Garbage block idx 11
    JR NZ, .brg_wr
    XOR A
.brg_wr:
    LD (HL), A
    INC HL
    INC C
    DJNZ .brg_fill
    POP HL
    POP BC
    DJNZ .brg_lp
    RET

; ============================================================================
; STATE 2: PAUSE & STATE 3: RESULT
; ============================================================================
PAUSE_UPDATE:
    LD HL, V_KEY_PSE
    CALL CHECK_EDGE
    JR NZ, .p_res
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR NZ, .p_res
    LD HL, V_KEY_Q
    CALL CHECK_EDGE
    RET Z
    CALL ENTER_TITLE
    RET
.p_res:
    LD A, 1
    LD (G_STATE), A
    LD A, (CFG_MODE)
    CP 3
    JR Z, .pr_vs
    ; Restore solo pitch-black well
    LD B, 78
    LD C, 6
    LD D, 100
    LD E, 200
    LD A, 1
    CALL SC5_FILL_RECT
    JR .pr_inv
.pr_vs:
    ; Restore both VS pitch-black wells
    LD B, 12
    LD C, 28
    LD D, 80
    LD E, 160
    LD A, 1
    CALL SC5_FILL_RECT
    LD B, 164
    LD C, 28
    LD D, 80
    LD E, 160
    LD A, 1
    CALL SC5_FILL_RECT
    LD HL, CPU_DISP_PRV
    LD DE, CPU_DISP_PRV + 1
    LD BC, 199
    LD (HL), 0
    LDIR
    LD A, 1
    LD (CPU_DIRTY), A
.pr_inv:
    LD HL, RAM_DISP_PRV
    LD DE, RAM_DISP_PRV + 1
    LD BC, 199
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS
    LD HL, MSG_RES
    CALL TET_LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    RET

TRIGGER_RESULT:
    LD (G_RESULT), A
    LD A, 3
    LD (G_STATE), A
    LD A, 1
    LD (G_DIRTY), A
    LD (CPU_DIRTY), A
    LD (HUD_DIRTY), A
    CALL DEBOUNCE_ALL_KEYS

    XOR A
    LD (G_NEW_REC), A
    LD A, (CFG_MODE)
    OR A
    JR Z, .rec_mara
    CP 1
    JR Z, .rec_40l
    CP 2
    JR Z, .rec_ult
    ; VS CPU Win counter update!
    LD A, (G_RESULT)
    CP 3
    JR NZ, .vs_cpu_w
    LD HL, VS_P1_WINS
    LD A, (HL)
    CP 99
    JR NC, .rec_done
    INC (HL)
    JR .rec_done
.vs_cpu_w:
    LD HL, VS_CPU_WINS
    LD A, (HL)
    CP 99
    JR NC, .rec_done
    INC (HL)
    JR .rec_done
.rec_ult:
    LD HL, HI_ULTRA
    CALL CMP_SCORE_GT_HL
    JR NC, .rec_done
    LD HL, G_SCORE
    LD DE, HI_ULTRA
    LD BC, 3
    LDIR
    LD A, 1
    LD (G_NEW_REC), A
    JR .rec_done
.rec_mara:
    LD HL, HI_MARA
    CALL CMP_SCORE_GT_HL
    JR NC, .rec_done
    LD HL, G_SCORE
    LD DE, HI_MARA
    LD BC, 3
    LDIR
    LD A, 1
    LD (G_NEW_REC), A
    JR .rec_done
.rec_40l:
    LD A, (G_RESULT)
    CP 1
    JR NZ, .rec_done
    LD HL, (G_TOTAL_F)
    LD DE, (HI_SPRINT_F)
    OR A
    SBC HL, DE
    JR NC, .rec_done
    LD HL, (G_TOTAL_F)
    LD (HI_SPRINT_F), HL
    LD A, (G_MIN)
    LD (HI_SPRINT_M), A
    LD A, (G_SEC)
    LD (HI_SPRINT_S), A
    LD A, 1
    LD (G_NEW_REC), A
.rec_done:
    LD A, (G_RESULT)
    OR A
    JR Z, .res_go
    CP 1
    JR Z, .res_40
    CP 2
    JR Z, .res_tu
    CP 3
    JR Z, .res_win
    LD HL, MSG_CPUWIN
    LD A, 5
    JR .res_log
.res_win:
    LD HL, MSG_YOUWIN
    LD A, 7
    JR .res_log
.res_tu:
    LD HL, MSG_TIMEUP
    LD A, 7
    JR .res_log
.res_40:
    LD HL, MSG_40CLR
    LD A, 7
    JR .res_log
.res_go:
    LD HL, MSG_GO1
    LD A, 5
.res_log:
    CALL PLAY_SFX
    CALL TET_LOG_PUSH
    LD A, (G_NEW_REC)
    OR A
    JR Z, .res_no_nr
    LD HL, MSG_NEWREC
    CALL TET_LOG_PUSH
    JR .res_p2
.res_no_nr:
    LD A, (CFG_MODE)
    CP 3
    JR Z, .res_p2
    LD HL, MSG_RETRY_H
    CALL TET_LOG_PUSH
.res_p2:
    LD HL, MSG_GO2
    CALL TET_LOG_PUSH
    RET

RESULT_UPDATE:
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR NZ, .ru_retry
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR NZ, .ru_retry
    LD HL, V_KEY_Q
    CALL CHECK_EDGE
    JR NZ, .ru_title
    LD HL, V_KEY_PSE
    CALL CHECK_EDGE
    RET Z
.ru_title:
    CALL ENTER_TITLE
    RET
.ru_retry:
    CALL TET_START_GAME
    RET

; ============================================================================
; CORE 1P TETRIS ENGINE
; ============================================================================
TET_SYNC_DROP_SPD:
    LD A, (G_LEVEL)
    OR A
    JR NZ, .ts1
    LD A, 1
.ts1:
    CP 16
    JR C, .ts2
    LD A, 15
.ts2:
    DEC A
    LD E, A
    LD D, 0
    LD HL, GRAV_TABLE
    ADD HL, DE
    LD A, (HL)
    LD (G_DROP_SPD), A
    RET

BAG_INIT:
    CALL BAG_FILL_NEXT
    LD HL, BAG_NXT
    LD DE, BAG_CUR
    LD BC, 7
    LDIR
    CALL BAG_FILL_NEXT
    XOR A
    LD (BAG_IDX), A
    RET

BAG_FILL_NEXT:
    LD HL, BAG_NXT
    XOR A
    LD B, 7
.bf_f:
    LD (HL), A
    INC HL
    INC A
    DJNZ .bf_f
    LD B, 6
.bf_sh:
    PUSH BC
    CALL NEXT_RNG
    LD C, B
    INC C
.bf_mod:
    CP C
    JR C, .bf_md
    SUB C
    JR .bf_mod
.bf_md:
    LD E, A
    LD D, 0
    LD HL, BAG_NXT
    ADD HL, DE
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, BAG_NXT
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD C, A
    LD A, (DE)
    LD (HL), A
    LD A, C
    LD (DE), A
    POP BC
    DJNZ .bf_sh
    RET

BAG_POP:
    LD A, (BAG_IDX)
    LD E, A
    LD D, 0
    LD HL, BAG_CUR
    ADD HL, DE
    LD A, (HL)
    PUSH AF
    LD A, (BAG_IDX)
    INC A
    CP 7
    JR C, .bp_ok
    LD HL, BAG_NXT
    LD DE, BAG_CUR
    LD BC, 7
    LDIR
    CALL BAG_FILL_NEXT
    XOR A
.bp_ok:
    LD (BAG_IDX), A
    LD A, 1
    LD (BOX_DIRTY), A
    POP AF
    RET

GET_BAG_PEEK:
    LD E, A
    LD D, 0
    LD HL, BAG_CUR
    ADD HL, DE
    LD A, (HL)
    RET

TET_SPAWN_NEXT:
    CALL BAG_POP
    LD (P_TYPE), A
    XOR A
    LD (P_HOLD_USED), A
    JR TET_SPAWN_CURRENT

TET_SPAWN_CURRENT:
    XOR A
    LD (P_ROT), A
    LD (G_LOCK_TMR), A
    LD (G_LOCK_RST), A
    LD (G_LOCK_ON), A
    LD (G_DROP_TMR), A
    LD (P_LAST_ROT), A
    LD (P_KICK_IDX), A
    LD A, 3
    LD (P_X), A
    LD A, 4
    LD (P_Y), A
    LD (P_LOWEST_Y), A
    CALL TET_CHECK_FIT
    JR Z, .sp_ok
    LD A, 3
    LD (P_Y), A
    LD (P_LOWEST_Y), A
    CALL TET_CHECK_FIT
    JR Z, .sp_ok
    ; Topped out! In VS CPU -> CPU WINS (4), else GAME OVER (0)
    LD A, (CFG_MODE)
    CP 3
    LD A, 4
    JR Z, .sp_res
    XOR A
.sp_res:
    CALL TRIGGER_RESULT
    RET
.sp_ok:
    LD A, 1
    LD (G_DIRTY), A
    LD (BOX_DIRTY), A
    RET

TET_DO_HOLD:
    LD A, (P_HOLD_USED)
    OR A
    RET NZ
    LD A, 1
    LD (P_HOLD_USED), A
    LD A, (P_HOLD)
    CP $FF
    JR NZ, .h_swap
    LD A, (P_TYPE)
    LD (P_HOLD), A
    CALL BAG_POP
    LD (P_TYPE), A
    JR .h_fin
.h_swap:
    LD B, A
    LD A, (P_TYPE)
    LD (P_HOLD), A
    LD A, B
    LD (P_TYPE), A
.h_fin:
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_HOLD
    CALL TET_LOG_PUSH
    CALL TET_SPAWN_CURRENT
    RET

TET_ON_LOCK_RESET:
    LD A, (G_LOCK_ON)
    OR A
    RET Z
    LD A, (G_LOCK_RST)
    CP 15
    RET NC
    INC A
    LD (G_LOCK_RST), A
    XOR A
    LD (G_LOCK_TMR), A
    RET

TET_TRY_ROTATE:
    LD (TMP_6), A
    LD A, (P_TYPE)
    CP 1
    RET Z
    LD A, (P_X)
    LD (TMP_1), A
    LD A, (P_Y)
    LD (TMP_2), A
    LD A, (P_ROT)
    LD (TMP_3), A
    ADD A, A
    LD B, A
    LD A, (TMP_6)
    ADD A, B
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD E, A
    LD D, 0
    LD A, (P_TYPE)
    OR A
    JR NZ, .use_jlstz
    LD HL, KICK_I
    JR .got_tbl
.use_jlstz:
    LD HL, KICK_JLSTZ
.got_tbl:
    ADD HL, DE
    LD A, (TMP_6)
    OR A
    JR NZ, .do_ccw
    LD A, (TMP_3)
    INC A
    AND 3
    JR .set_nr
.do_ccw:
    LD A, (TMP_3)
    DEC A
    AND 3
.set_nr:
    LD (P_ROT), A
    XOR A
    LD (P_KICK_IDX), A
    LD B, 5
.kick_lp:
    PUSH BC
    PUSH HL
    LD A, (HL)
    LD B, A
    LD A, (TMP_1)
    ADD A, B
    LD (P_X), A
    INC HL
    LD A, (HL)
    LD B, A
    LD A, (TMP_2)
    ADD A, B
    LD (P_Y), A
    CALL TET_CHECK_FIT
    POP HL
    POP BC
    JR Z, .rot_ok
    INC HL
    INC HL
    LD A, (P_KICK_IDX)
    INC A
    LD (P_KICK_IDX), A
    DJNZ .kick_lp
    LD A, (TMP_1)
    LD (P_X), A
    LD A, (TMP_2)
    LD (P_Y), A
    LD A, (TMP_3)
    LD (P_ROT), A
    RET
.rot_ok:
    LD A, 1
    LD (P_LAST_ROT), A
    LD (G_DIRTY), A
    CALL TET_ON_LOCK_RESET
    LD A, 1
    CALL PLAY_SFX
    RET

TET_TICK_CLOCK:
    LD HL, (G_TOTAL_F)
    INC HL
    LD (G_TOTAL_F), HL
    LD A, (CFG_MODE)
    CP 2
    JR Z, .clk_down
    LD HL, G_SEC_F
    INC (HL)
    LD A, (HL)
    CP 60
    RET C
    LD (HL), 0
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, G_SEC
    INC (HL)
    LD A, (HL)
    CP 60
    RET C
    LD (HL), 0
    LD HL, G_MIN
    LD A, (HL)
    CP 99
    RET NC
    INC (HL)
    RET
.clk_down:
    LD A, (G_SEC_F)
    OR A
    JR NZ, .cd_f
    LD A, (G_SEC)
    OR A
    JR NZ, .cd_s
    LD A, (G_MIN)
    OR A
    JR Z, .cd_zero
    DEC A
    LD (G_MIN), A
    LD A, 59
    LD (G_SEC), A
    LD (G_SEC_F), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.cd_s:
    DEC A
    LD (G_SEC), A
    LD A, 59
    LD (G_SEC_F), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.cd_f:
    DEC A
    LD (G_SEC_F), A
    RET
.cd_zero:
    LD A, 2
    CALL TRIGGER_RESULT
    RET

TET_UPDATE:
    LD HL, V_KEY_PSE
    CALL CHECK_EDGE
    JR Z, .no_pse
    LD A, 2
    LD (G_STATE), A
    CALL DEBOUNCE_ALL_KEYS
    LD A, (CFG_MODE)
    CP 3
    JR Z, .pse_vs
    LD B, 78
    LD C, 6
    LD D, 100
    LD E, 200
    LD A, 6
    CALL SC5_FILL_RECT
    LD HL, STR_PAUSED_C
    LD B, 109
    LD C, 102
    LD A, 15
    CALL SC5_DRAW_STR
    JR .pse_log
.pse_vs:
    LD B, 12
    LD C, 28
    LD D, 80
    LD E, 160
    LD A, 6
    CALL SC5_FILL_RECT
    LD B, 164
    LD C, 28
    LD D, 80
    LD E, 160
    LD A, 6
    CALL SC5_FILL_RECT
    LD HL, STR_PAUSED_C
    LD B, 32
    LD C, 104
    LD A, 15
    CALL SC5_DRAW_STR
    LD HL, STR_PAUSED_C
    LD B, 184
    LD C, 104
    LD A, 15
    CALL SC5_DRAW_STR
.pse_log:
    LD HL, MSG_PAUSED
    CALL TET_LOG_PUSH
    LD HL, MSG_P_HINT1
    CALL TET_LOG_PUSH
    LD HL, MSG_P_HINT2
    CALL TET_LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    RET
.no_pse:
    CALL TET_TICK_CLOCK
    LD A, (G_STATE)
    CP 1
    RET NZ
    CALL TET_TICK_DAS_ONLY

    LD A, (G_CLR_TMR)
    OR A
    JR Z, .no_clr_anim
    DEC A
    LD (G_CLR_TMR), A
    JR Z, .fin_clr_anim
    AND 1
    RET NZ
    LD A, 1
    LD (G_DIRTY), A
    RET
.fin_clr_anim:
    CALL TET_FINISH_LINE_CLEAR
    RET
.no_clr_anim:
    LD A, (G_ARE_TMR)
    OR A
    JR Z, .no_are
    DEC A
    LD (G_ARE_TMR), A
    RET NZ
    CALL TET_SPAWN_NEXT
    RET
.no_are:
    LD HL, V_KEY_HLD
    CALL CHECK_EDGE
    JR Z, .chk_cw
    CALL TET_DO_HOLD
    RET
.chk_cw:
    LD HL, V_KEY_CW
    CALL CHECK_EDGE
    JR Z, .chk_ccw
    XOR A
    CALL TET_TRY_ROTATE
.chk_ccw:
    LD HL, V_KEY_CCW
    CALL CHECK_EDGE
    JR Z, .chk_drp
    LD A, 1
    CALL TET_TRY_ROTATE
.chk_drp:
    LD HL, V_KEY_U
    CALL CHECK_EDGE
    JR NZ, .do_hd
    LD HL, V_KEY_SP
    CALL CHECK_EDGE
    JR Z, .chk_lr
.do_hd:
    XOR A
    LD (TMP_7), A
.hd_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR NZ, .hd_done
    LD HL, TMP_7
    INC (HL)
    JR .hd_lp
.hd_done:
    LD HL, P_Y
    DEC (HL)
    LD A, (TMP_7)
    OR A
    JR Z, .hd_lock
    ADD A, A
    LD E, A
    LD D, 0
    CALL ADD_SCORE_DE
    LD A, 1
    LD (HUD_DIRTY), A
    XOR A
    LD (P_LAST_ROT), A
.hd_lock:
    LD A, 9
    CALL PLAY_SFX
    CALL TET_LOCK_AND_CLEAR
    RET
.chk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .chk_r
    LD A, (V_DAS_L)
    CP 1
    JR Z, .mv_l
    LD B, A
    LD A, (CFG_DAS)
    CP B
    JR NC, .chk_r
    LD A, B
    LD HL, CFG_DAS
    SUB (HL)
    LD C, A
    LD A, (CFG_ARR)
    CP 1
    JR Z, .mv_l
    LD A, C
    AND 1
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
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL TET_ON_LOCK_RESET
    LD A, 8
    CALL PLAY_SFX
.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_grav
    LD A, (V_DAS_R)
    CP 1
    JR Z, .mv_r
    LD B, A
    LD A, (CFG_DAS)
    CP B
    JR NC, .chk_grav
    LD A, B
    LD HL, CFG_DAS
    SUB (HL)
    LD C, A
    LD A, (CFG_ARR)
    CP 1
    JR Z, .mv_r
    LD A, C
    AND 1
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
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL TET_ON_LOCK_RESET
    LD A, 8
    CALL PLAY_SFX
.chk_grav:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    PUSH AF
    LD HL, P_Y
    DEC (HL)
    POP AF
    JR NZ, .is_grounded
    XOR A
    LD (G_LOCK_ON), A
    LD A, (G_DROP_SPD)
    OR A
    JR NZ, .grav_norm
.g20_lp:
    LD HL, P_Y
    INC (HL)
    CALL TET_CHECK_FIT
    JR Z, .g20_lp
    LD HL, P_Y
    DEC (HL)
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    CALL TET_UPDATE_LOWEST_Y
    RET
.grav_norm:
    LD HL, G_DROP_TMR
    INC (HL)
    LD A, (V_KEY_D)
    OR A
    LD A, (G_DROP_SPD)
    JR Z, .cg_c
    CP 2
    JR C, .cg_c
    LD A, 2
.cg_c:
    CP (HL)
    RET NC
    LD (HL), 0
    LD HL, P_Y
    INC (HL)
    XOR A
    LD (P_LAST_ROT), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, (V_KEY_D)
    OR A
    JR Z, .no_sd_pts
    LD DE, 1
    CALL ADD_SCORE_DE
    LD A, 1
    LD (HUD_DIRTY), A
.no_sd_pts:
    CALL TET_UPDATE_LOWEST_Y
    RET
.is_grounded:
    LD A, 1
    LD (G_LOCK_ON), A
    LD HL, G_LOCK_TMR
    INC (HL)
    LD A, (HL)
    CP 30
    JR NC, .do_lock
    CP 18
    RET C
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, 1
    LD (G_DIRTY), A
    RET
.do_lock:
    CALL TET_LOCK_AND_CLEAR
    RET

TET_UPDATE_LOWEST_Y:
    LD A, (P_Y)
    LD HL, P_LOWEST_Y
    CP (HL)
    RET C
    RET Z
    LD (HL), A
    XOR A
    LD (G_LOCK_RST), A
    LD (G_LOCK_TMR), A
    RET

TET_TICK_DAS_ONLY:
    LD A, (V_KEY_L)
    OR A
    JR Z, .td_nl
    LD HL, V_DAS_L
    LD A, (HL)
    CP 200
    JR NC, .td_r
    INC (HL)
    JR .td_r
.td_nl:
    XOR A
    LD (V_DAS_L), A
.td_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .td_nr
    LD HL, V_DAS_R
    LD A, (HL)
    CP 200
    RET NC
    INC (HL)
    RET
.td_nr:
    XOR A
    LD (V_DAS_R), A
    RET

GET_SHAPE_IX:
    LD A, (P_TYPE)
    LD B, A
    LD A, (P_ROT)
GET_SHAPE_IX_BA:
    LD C, A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, C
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
    CP 24
    JR NC, .cf_no
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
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

IS_CELL_SOLID:
    LD A, B
    CP 10
    JR NC, .ics_yes
    LD A, C
    CP 24
    JR NC, .ics_yes
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, A
    ADD A, D
    ADD A, B
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .ics_no
.ics_yes:
    LD A, 1
    RET
.ics_no:
    XOR A
    RET

DETECT_TSPIN:
    XOR A
    LD (G_TSPIN), A
    LD A, (P_TYPE)
    CP 2
    RET NZ
    LD A, (P_LAST_ROT)
    OR A
    RET Z
    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_0), A
    LD A, (P_X)
    ADD A, 2
    LD B, A
    LD A, (P_Y)
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_1), A
    LD A, (P_X)
    LD B, A
    LD A, (P_Y)
    ADD A, 2
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_2), A
    LD A, (P_X)
    ADD A, 2
    LD B, A
    LD A, (P_Y)
    ADD A, 2
    LD C, A
    CALL IS_CELL_SOLID
    LD (TMP_3), A
    LD A, (TMP_0)
    LD HL, TMP_1
    ADD A, (HL)
    INC HL
    ADD A, (HL)
    INC HL
    ADD A, (HL)
    CP 3
    RET C
    LD A, (P_KICK_IDX)
    CP 4
    JR Z, .ts_norm
    LD A, (P_ROT)
    OR A
    JR Z, .fr0
    CP 1
    JR Z, .fr1
    CP 2
    JR Z, .fr2
    LD A, (TMP_0)
    LD HL, TMP_2
    ADD A, (HL)
    JR .chk_fr
.fr0:
    LD A, (TMP_0)
    LD HL, TMP_1
    ADD A, (HL)
    JR .chk_fr
.fr1:
    LD A, (TMP_1)
    LD HL, TMP_3
    ADD A, (HL)
    JR .chk_fr
.fr2:
    LD A, (TMP_2)
    LD HL, TMP_3
    ADD A, (HL)
.chk_fr:
    CP 2
    JR Z, .ts_norm
    LD A, 1
    LD (G_TSPIN), A
    RET
.ts_norm:
    LD A, 2
    LD (G_TSPIN), A
    RET

TET_LOCK_AND_CLEAR:
    CALL DETECT_TSPIN
    CALL GET_SHAPE_IX
    LD A, (P_TYPE)
    INC A
    LD (TMP_0), A
    XOR A
    LD (TMP_5), A
    LD B, 4
.lk_lp:
    LD A, (P_X)
    ADD A, (IX+0)
    LD C, A
    LD A, (P_Y)
    ADD A, (IX+1)
    CP 4
    JR C, .lk_buf
    LD HL, TMP_5
    INC (HL)
.lk_buf:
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

    LD A, (TMP_5)
    OR A
    JR NZ, .scan_full
    LD A, (CFG_MODE)
    CP 3
    LD A, 4
    JR Z, .lk_ov
    XOR A
.lk_ov:
    CALL TRIGGER_RESULT
    RET

.scan_full:
    XOR A
    LD (CLR_CNT), A
    LD D, 0
.sf_row:
    LD A, D
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E
    LD L, A
    LD H, RAM_BOARD / 256
    LD B, 10
.sf_chk:
    LD A, (HL)
    OR A
    JR Z, .sf_nxt
    INC HL
    DJNZ .sf_chk
    LD A, (CLR_CNT)
    CP 4
    JR NC, .sf_nxt
    LD E, A
    LD HL, CLR_ROWS
    LD B, 0
    LD C, E
    ADD HL, BC
    LD (HL), D
    INC A
    LD (CLR_CNT), A
.sf_nxt:
    INC D
    LD A, D
    CP 24
    JR C, .sf_row

    LD A, (CLR_CNT)
    OR A
    JR NZ, .has_clears
    LD A, $FF
    LD (G_REN), A
    LD A, (G_TSPIN)
    OR A
    JR Z, .no_ts0
    LD HL, G_TSPIN_CNT
    INC (HL)
    CP 2
    JR Z, .ts0_n
    LD DE, 100
    CALL ADD_SCORE_DE_X_LVL
    LD HL, MSG_TS_MINI
    JR .ts0_log
.ts0_n:
    LD DE, 400
    CALL ADD_SCORE_DE_X_LVL
    LD HL, MSG_TSPIN
.ts0_log:
    CALL TET_LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 7
    CALL PLAY_SFX
    JR .go_are
.no_ts0:
    LD A, (SFX_TMR)
    OR A
    JR NZ, .go_are
    LD A, 2
    CALL PLAY_SFX
.go_are:
    ; In VS CPU mode, rise pending garbage on 0-line lock!
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_p1g
    CALL P1_APPLY_GARBAGE
.no_p1g:
    CALL CHECK_PINCH
    LD A, 2
    LD (G_ARE_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.has_clears:
    LD A, 12
    LD (G_CLR_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, (CLR_CNT)
    CP 4
    JR Z, .hc_fan
    LD A, (G_TSPIN)
    OR A
    JR NZ, .hc_fan
    LD A, 3
    CALL PLAY_SFX
    RET
.hc_fan:
    LD A, 7
    CALL PLAY_SFX
    RET

CHECK_PINCH:
    LD HL, RAM_BOARD
    LD B, 100
.cp_lp:
    LD A, (HL)
    OR A
    JR NZ, .cp_hi
    INC HL
    DJNZ .cp_lp
    XOR A
    LD (G_PINCH), A
    RET
.cp_hi:
    LD A, (G_PINCH)
    OR A
    RET NZ
    LD A, 1
    LD (G_PINCH), A
    LD HL, MSG_PINCH
    CALL TET_LOG_PUSH
    RET

TET_FINISH_LINE_CLEAR:
    LD A, (CLR_CNT)
    LD B, A
    LD IX, CLR_ROWS
.col_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .col_top0
    LD E, A
.col_sh:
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
    DEC E
    JR NZ, .col_sh
.col_top0:
    LD HL, RAM_BOARD
    LD B, 10
.col_z0:
    LD (HL), 0
    INC HL
    DJNZ .col_z0
    INC IX
    POP BC
    DJNZ .col_lp

    XOR A
    LD (TMP_6), A
    LD (VS_ATK_TMP), A      ; base VS attack lines
    LD A, (G_TSPIN)
    OR A
    JR NZ, .sc_tspin
    LD A, (CLR_CNT)
    CP 1
    JR Z, .sc_1
    CP 2
    JR Z, .sc_2
    CP 3
    JR Z, .sc_3
    LD DE, 800
    LD A, 1
    LD (TMP_6), A
    LD A, 4
    LD (VS_ATK_TMP), A
    LD HL, MSG_TETRIS
    JR .sc_got
.sc_1: LD DE, 100
    LD HL, MSG_SINGLE
    JR .sc_got
.sc_2: LD DE, 300
    LD A, 1
    LD (VS_ATK_TMP), A
    LD HL, MSG_DOUBLE
    JR .sc_got
.sc_3: LD DE, 500
    LD A, 2
    LD (VS_ATK_TMP), A
    LD HL, MSG_TRIPLE
    JR .sc_got
.sc_tspin:
    LD HL, G_TSPIN_CNT
    INC (HL)
    LD A, 1
    LD (TMP_6), A
    LD A, (G_TSPIN)
    CP 1
    JR Z, .sc_ts_mini
    LD A, (CLR_CNT)
    CP 1
    JR Z, .tsn1
    CP 2
    JR Z, .tsn2
    LD DE, 1600
    LD A, 6
    LD (VS_ATK_TMP), A
    LD HL, MSG_TST
    JR .sc_got
.tsn1: LD DE, 800
    LD A, 2
    LD (VS_ATK_TMP), A
    LD HL, MSG_TSS
    JR .sc_got
.tsn2: LD DE, 1200
    LD A, 4
    LD (VS_ATK_TMP), A
    LD HL, MSG_TSD
    JR .sc_got
.sc_ts_mini:
    LD A, (CLR_CNT)
    CP 1
    JR Z, .tsm1
    LD DE, 400
    LD A, 1
    LD (VS_ATK_TMP), A
    LD HL, MSG_TSM2
    JR .sc_got
.tsm1: LD DE, 200
    LD HL, MSG_TSM1
.sc_got:
    PUSH HL
    LD A, (TMP_6)
    OR A
    JR Z, .b2b_break
    LD A, (G_B2B)
    OR A
    JR Z, .b2b_set
    LD H, D
    LD L, E
    SRL H
    RR L
    ADD HL, DE
    EX DE, HL
    LD A, 1
    LD (TMP_7), A
    LD HL, VS_ATK_TMP
    INC (HL)                ; B2B +1 attack!
    JR .b2b_done
.b2b_set:
    LD A, 1
    LD (G_B2B), A
    XOR A
    LD (TMP_7), A
    JR .b2b_done
.b2b_break:
    XOR A
    LD (G_B2B), A
    LD (TMP_7), A
.b2b_done:
    CALL ADD_SCORE_DE_X_LVL
    POP HL
    CALL TET_LOG_PUSH
    LD A, (TMP_7)
    OR A
    JR Z, .chk_ren
    LD HL, MSG_B2B
    CALL TET_LOG_PUSH
.chk_ren:
    LD HL, G_REN
    INC (HL)
    LD A, (HL)
    OR A
    JR Z, .chk_pc
    LD HL, G_MAX_REN
    CP (HL)
    JR C, .ren_add
    LD (HL), A
.ren_add:
    ; REN bonus to VS attack
    CP 2
    JR C, .ren_sc
    LD HL, VS_ATK_TMP
    INC (HL)
    CP 4
    JR C, .ren_sc
    INC (HL)
.ren_sc:
    LD B, A
    LD DE, 50
.ren_lp:
    PUSH BC
    CALL ADD_SCORE_DE_X_LVL
    POP BC
    DJNZ .ren_lp
.chk_pc:
    LD HL, RAM_BOARD
    LD B, 240
.pc_lp:
    LD A, (HL)
    OR A
    JR NZ, .no_pc
    INC HL
    DJNZ .pc_lp
    LD A, (CLR_CNT)
    CP 1
    JR Z, .pc1
    CP 2
    JR Z, .pc2
    CP 3
    JR Z, .pc3
    LD DE, 2000
    JR .pc_add
.pc1: LD DE, 800
    JR .pc_add
.pc2: LD DE, 1200
    JR .pc_add
.pc3: LD DE, 1800
.pc_add:
    CALL ADD_SCORE_DE_X_LVL
    LD HL, VS_ATK_TMP
    LD A, (HL)
    ADD A, 10
    LD (HL), A
    LD HL, MSG_PC
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX
.no_pc:
    ; Send VS CPU garbage if in VS mode!
    LD A, (CFG_MODE)
    CP 3
    JR NZ, .no_vs_atk
    LD A, (VS_ATK_TMP)
    CALL VS_P1_SEND_ATTACK
.no_vs_atk:
    LD HL, (G_LINES)
    LD A, (CLR_CNT)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (G_LINES), HL
    LD A, (CFG_MODE)
    CP 1
    JR NZ, .chk_lvup
    LD A, H
    OR A
    JR NZ, .win_40l
    LD A, L
    CP 40
    JR C, .no_lvup
.win_40l:
    XOR A
    LD (CLR_CNT), A
    LD A, 1
    CALL TRIGGER_RESULT
    RET
.chk_lvup:
    LD A, (CFG_MODE)
    CP 3
    JR Z, .no_lvup          ; Keep steady gravity in VS CPU
    LD HL, (G_LINES)
    LD B, 1
    LD DE, 10
.lv_div:
    OR A
    SBC HL, DE
    JR C, .lv_done
    INC B
    LD A, B
    CP 15
    JR C, .lv_div
    LD B, 15
.lv_done:
    LD A, (G_LEVEL)
    CP B
    JR NC, .no_lvup
    LD A, B
    LD (G_LEVEL), A
    CALL TET_SYNC_DROP_SPD
    LD HL, MSG_LVUP
    CALL TET_LOG_PUSH
    LD A, 7
    CALL PLAY_SFX
.no_lvup:
    CALL CHECK_PINCH
    XOR A
    LD (CLR_CNT), A
    LD A, 2
    LD (G_ARE_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; INPUT, RNG, MATH, FORMAT & PSG 3CH AUDIO ENGINE
; ============================================================================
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
    LD (V_KEY_U), A
    LD (V_KEY_SP), A
    LD (V_KEY_CW), A
    LD (V_KEY_CCW), A
    LD (V_KEY_HLD), A
    LD (V_KEY_PSE), A
    LD (V_KEY_Q), A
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
    LD (V_KEY_U), A
.nu:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_SP), A
.ns:
    LD A, 7
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .nesc
    LD A, 1
    LD (V_KEY_PSE), A
.nesc:
    BIT 7, B
    JR NZ, .nret
    LD A, 1
    LD (V_KEY_SP), A
.nret:
    LD A, 6
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .nsh
    LD A, 1
    LD (V_KEY_HLD), A
.nsh:
    BIT 5, B
    JR NZ, .nf1
    LD A, 1
    LD (V_KEY_PSE), A
.nf1:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_CCW), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_CW), A
.nx:
    LD A, 4
    CALL SNSMAT
    BIT 6, A
    JR NZ, .nq
    LD A, 1
    LD (V_KEY_Q), A
.nq:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .nc
    LD A, 1
    LD (V_KEY_HLD), A
.nc:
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
    LD (V_KEY_U), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_CCW), A
.jt2:
    LD A, 3
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_CW), A
    RET

DEBOUNCE_ALL_KEYS:
    LD A, 1
    LD (V_KEY_L_O), A
    LD (V_KEY_R_O), A
    LD (V_KEY_D_O), A
    LD (V_KEY_U_O), A
    LD (V_KEY_SP_O), A
    LD (V_KEY_CW_O), A
    LD (V_KEY_CCW_O), A
    LD (V_KEY_HLD_O), A
    LD (V_KEY_PSE_O), A
    LD (V_KEY_Q_O), A
    RET

CHECK_EDGE:
    LD A, (HL)
    LD B, A
    INC HL
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    OR A
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 24
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 24
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 23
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

ADD_SCORE_DE:
    LD HL, G_SCORE
    LD A, (HL)
    ADD A, E
    LD (HL), A
    INC HL
    LD A, (HL)
    ADC A, D
    LD (HL), A
    INC HL
    LD A, (HL)
    ADC A, 0
    LD (HL), A
    RET

ADD_SCORE_DE_X_LVL:
    LD A, (G_LEVEL)
    OR A
    RET Z
    LD B, A
.asl_lp:
    PUSH BC
    CALL ADD_SCORE_DE
    POP BC
    DJNZ .asl_lp
    RET

FMT_DEC7_AT_HL:
    LD DE, SC_TMP
    LD BC, 3
    LDIR
    LD IX, POW10_24
    LD DE, NUM_STR
    LD B, 7
.f7_dig:
    PUSH BC
    LD C, '0'
.f7_sub:
    LD A, (SC_TMP)
    SUB (IX+0)
    LD L, A
    LD A, (SC_TMP+1)
    SBC A, (IX+1)
    LD H, A
    LD A, (SC_TMP+2)
    SBC A, (IX+2)
    JR C, .f7_done_d
    LD (SC_TMP+2), A
    LD A, H
    LD (SC_TMP+1), A
    LD A, L
    LD (SC_TMP), A
    INC C
    JR .f7_sub
.f7_done_d:
    LD A, C
    LD (DE), A
    INC DE
    INC IX
    INC IX
    INC IX
    POP BC
    DJNZ .f7_dig
    XOR A
    LD (DE), A
    RET

CMP_SCORE_GT_HL:
    INC HL
    INC HL
    LD A, (G_SCORE+2)
    CP (HL)
    JR NZ, .cs_d
    DEC HL
    LD A, (G_SCORE+1)
    CP (HL)
    JR NZ, .cs_d
    DEC HL
    LD A, (G_SCORE)
    CP (HL)
    JR Z, .cs_no
.cs_d:
    CCF
    RET
.cs_no:
    OR A
    RET

POW10_24:
    DB $40, $42, $0F
    DB $A0, $86, $01
    DB $10, $27, $00
    DB $E8, $03, $00
    DB $64, $00, $00
    DB $0A, $00, $00
    DB $01, $00, $00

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

FMT_TIME_BC:
    PUSH BC
    LD A, B
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+1), A
    LD A, ':'
    LD (TIME_STR+2), A
    POP BC
    LD A, C
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR+3), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+4), A
    XOR A
    LD (TIME_STR+5), A
    RET

; Format "00-00" into TIME_STR from VS_P1_WINS & VS_CPU_WINS
FMT_VS_SCORE:
    LD A, (VS_P1_WINS)
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+1), A
    LD A, '-'
    LD (TIME_STR+2), A
    LD A, (VS_CPU_WINS)
    CALL FMT_DEC2
    LD A, (NUM_STR)
    LD (TIME_STR+3), A
    LD A, (NUM_STR+1)
    LD (TIME_STR+4), A
    XOR A
    LD (TIME_STR+5), A
    RET

FMT_DEC3_16B:
    LD B, '0'
    LD DE, 100
.f3h:
    OR A
    SBC HL, DE
    JR C, .f3ha
    INC B
    JR .f3h
.f3ha:
    ADD HL, DE
    LD A, L
    LD C, '0'
.f3t:
    CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t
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

; --- AY-3-8910 PSG 3ch Audio Engine ---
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
    CP 6
    JR Z, .chk_quiet
    CP 8
    JR Z, .chk_quiet
    JR .set_sfx
.chk_quiet:
    LD B, A
    LD A, (SFX_TMR)
    OR A
    RET NZ
    LD A, B
.set_sfx:
    LD (SFX_TYPE), A
    XOR A
    LD (SFX_STEP), A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .t1
    CP 2
    JR Z, .t2
    CP 3
    JR Z, .t3
    CP 4
    JR Z, .t4
    CP 5
    JR Z, .t5
    CP 6
    JR Z, .t6
    CP 7
    JR Z, .t7
    CP 8
    JR Z, .t8
    LD A, 6
    LD (SFX_TMR), A
    RET
.t1: LD A, 4
    LD (SFX_TMR), A
    RET
.t2: LD A, 3
    LD (SFX_TMR), A
    RET
.t3: LD A, 12
    LD (SFX_TMR), A
    RET
.t4: LD A, 6
    LD (SFX_TMR), A
    RET
.t5: LD A, 28
    LD (SFX_TMR), A
    RET
.t6: LD A, 1
    LD (SFX_TMR), A
    RET
.t7: LD A, 20
    LD (SFX_TMR), A
    RET
.t8: LD A, 2
    LD (SFX_TMR), A
    RET

PSG_GET_NOTE_DE:
    OR A
    JR Z, .gn_rest
    DEC A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PSG_NOTE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    RET
.gn_rest:
    LD DE, 0
    RET

PSG_UPDATE:
    LD A, (G_STATE)
    CP 1
    JR NZ, .bgm_mute
    LD A, (CFG_BGM)
    CP 3
    JR C, .bgm_active
.bgm_mute:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    JP .sfx_upd
.bgm_active:
    LD A, (G_PINCH)
    OR A
    LD B, 9
    JR Z, .bg_spd_ok
    LD B, 6
.bg_spd_ok:
    LD A, (BGM_TMR)
    OR A
    JR NZ, .bg_env
    LD A, (CFG_BGM)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BGM_TRACK_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, (BGM_IDX)
    AND 63
    LD L, A
    LD H, 0
    ADD HL, DE
    PUSH HL
    LD A, (HL)
    CALL PSG_GET_NOTE_DE
    LD A, D
    OR E
    JR Z, .cha_rest
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, D
    CALL PSG_OUT
    LD A, 10
    LD (BGM_VOL_A), A
    JR .cha_done
.cha_rest:
    XOR A
    LD (BGM_VOL_A), A
.cha_done:
    POP HL
    LD DE, 64
    ADD HL, DE
    LD A, (HL)
    CALL PSG_GET_NOTE_DE
    LD A, D
    OR E
    JR Z, .chb_rest
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, D
    CALL PSG_OUT
    LD A, 8
    LD (BGM_VOL_B), A
    JR .chb_done
.chb_rest:
    XOR A
    LD (BGM_VOL_B), A
.chb_done:
    LD A, (BGM_IDX)
    INC A
    AND 63
    LD (BGM_IDX), A
    JR .bg_tick
.bg_env:
    LD A, (BGM_TMR)
    AND 1
    JR Z, .env_b
    LD A, (BGM_VOL_A)
    CP 5
    JR C, .env_b
    DEC A
    LD (BGM_VOL_A), A
.env_b:
    LD A, (BGM_TMR)
    CP 3
    JR C, .bg_tick
    LD A, (BGM_VOL_B)
    OR A
    JR Z, .bg_tick
    SUB 2
    JR NC, .eb_st
    XOR A
.eb_st:
    LD (BGM_VOL_B), A
.bg_tick:
    LD A, (BGM_VOL_A)
    LD E, A
    LD A, 8
    CALL PSG_OUT
    LD A, (BGM_VOL_B)
    LD E, A
    LD A, 9
    CALL PSG_OUT
    LD A, (BGM_TMR)
    INC A
    CP B
    JR C, .bt_st
    XOR A
.bt_st:
    LD (BGM_TMR), A
.sfx_upd:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD HL, SFX_STEP
    LD C, (HL)
    INC (HL)
    LD A, (SFX_TYPE)
    CP 9
    JP Z, .s9
    CP 8
    JP Z, .s8
    CP 7
    JP Z, .s7
    CP 6
    JP Z, .s6
    CP 5
    JP Z, .s5
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 2
    JP Z, .s2
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, $70
    SUB B
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.s2:
    LD A, 4
    LD E, $50
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 9
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.s3:
    LD A, (G_REN)
    CP $FF
    JR NZ, .s3_r
    XOR A
.s3_r:
    CP 8
    JR C, .s3_c
    LD A, 8
.s3_c:
    LD B, A
    ADD A, A
    ADD A, B
    LD B, A
    LD A, C
    CP 5
    JR C, .s3_p1
    LD A, $50
    JR .s3_p2
.s3_p1:
    LD A, $68
.s3_p2:
    SUB B
    SUB B
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 12
    SUB C
    CP 4
    JR NC, .s3_v
    LD A, 4
.s3_v:
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.s4:
    LD A, C
    CP 3
    LD E, $90
    JR C, .s4_o
    LD E, $60
.s4_o:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s5:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, C
    SRL A
    SRL A
    SRL A
    INC A
    LD E, A
    LD A, 5
    CALL PSG_OUT
    LD A, (SFX_TMR)
    SRL A
    INC A
    CP 13
    JR C, .s5_v
    LD A, 12
.s5_v:
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 3
    CALL PSG_OUT
    RET
.s7:
    LD A, C
    SRL A
    SRL A
    CP 3
    JR C, .s7_idx
    LD A, 3
.s7_idx:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SFX_FANFARE_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, D
    CALL PSG_OUT
    LD A, 13
    LD B, C
    SRL B
    SRL B
    SUB B
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.s8:
    LD A, 4
    LD E, $38
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 6
    SUB C
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.s9:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 13
    SUB C
    LD E, A
    LD A, 10
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

SFX_FANFARE_TBL:
    DW 214, 170, 143, 107

DATA_PALETTE:
{palette_asm}

GRAV_TABLE:
    DB 48, 43, 38, 33, 28, 23, 18, 13, 8, 6, 4, 3, 2, 1, 0

STR_T_MODE:  DB "MODE SELECT", 0
STR_M_MARA:  DB "MARATHON", 0
STR_M_40L:   DB "40 LINES", 0
STR_M_ULT:   DB "ULTRA 2M", 0
STR_M_VS:    DB "VS CPU", 0
STR_T_OPT:   DB "OPTIONS", 0
STR_O_DAS_S: DB "DAS: STD", 0
STR_O_DAS_F: DB "DAS: FAST", 0
STR_O_GH_ON: DB "GHOST: ON", 0
STR_O_GH_OF: DB "GHOST: OFF", 0
STR_O_BGM_A: DB "BGM: TYPE-A", 0
STR_O_BGM_B: DB "BGM: TYPE-B", 0
STR_O_BGM_C: DB "BGM: TYPE-C", 0
STR_O_BGM_O: DB "BGM: OFF", 0
STR_O_CPU_E: DB "CPU: EASY", 0
STR_O_CPU_N: DB "CPU: NORM", 0
STR_O_CPU_H: DB "CPU: HARD", 0
STR_CUR:     DB ">", 0
STR_T_GO1:   DB "SPACE / Z", 0
STR_T_GO2:   DB "TO START!", 0
STR_T_BEST:  DB "BEST RECORD", 0
STR_NO_TIME: DB "--:--", 0
STR_T_CTRL:  DB "CONTROLS", 0
STR_HOLD:    DB "HOLD", 0
STR_BADGE:   DB "[MSX2 60]", 0
STR_SCORE:   DB "SCORE", 0
STR_LINES:   DB "LINES", 0
STR_LEFT:    DB "LEFT", 0
STR_LEVEL:   DB "LEVEL", 0
STR_TIME:    DB "TIME", 0
STR_20G:     DB "20G", 0
STR_B2B_TAG: DB "B2B", 0
STR_REN_TAG: DB "REN", 0
STR_NEXT:    DB "NEXT", 0
STR_LOGHDR:  DB "LOG", 0
STR_ESC_P:   DB "ESC:PAUSE", 0
STR_PAUSED_C: DB "P A U S E D", 0
STR_VS_1P:   DB "1P PLAYER", 0
STR_VS_HINT: DB "SP:DROP C:HLD", 0
STR_K1:      DB "L/R  MOVE", 0
STR_K2:      DB "Z/X  ROT", 0
STR_K3:      DB "C    HOLD", 0
STR_K4:      DB "U/SP DROP", 0
STR_K5:      DB "ESC  PAUSE", 0

MSG_M_MARA:  DB "> MARATHON", 0
MSG_M_40L:   DB "> 40 LINES!", 0
MSG_M_ULT:   DB "> ULTRA 2:00", 0
MSG_M_VS:    DB "> VS CPU!", 0
MSG_B2:      DB "> 7-BAG SRS", 0
MSG_B3:      DB "> GO!!", 0
MSG_HOLD:    DB "> HOLD SWAP", 0
MSG_SINGLE:  DB "> SINGLE", 0
MSG_DOUBLE:  DB "> DOUBLE!", 0
MSG_TRIPLE:  DB "> TRIPLE!", 0
MSG_TETRIS:  DB "> TETRIS!!", 0
MSG_TSPIN:   DB "> T-SPIN!", 0
MSG_TS_MINI: DB "> T-SPIN MINI", 0
MSG_TSS:     DB "> T-SPIN SGL!", 0
MSG_TSD:     DB "> T-SPIN DBL!", 0
MSG_TST:     DB "> T-SPIN TPL!", 0
MSG_TSM1:    DB "> MINI SGL!", 0
MSG_TSM2:    DB "> MINI DBL!", 0
MSG_B2B:     DB "> B2B X1.5!", 0
MSG_PC:      DB "> PERFECT!!", 0
MSG_LVUP:    DB "> LEVEL UP!", 0
MSG_PAUSED:  DB "> PAUSED", 0
MSG_P_HINT1: DB "> ESC:RESUME", 0
MSG_P_HINT2: DB "> Q:TITLE", 0
MSG_RES:     DB "> RESUMED!", 0
MSG_GO1:     DB "> GAME OVER!", 0
MSG_40CLR:   DB "> 40L CLEAR!", 0
MSG_TIMEUP:  DB "> TIME UP!", 0
MSG_YOUWIN:  DB "> YOU WIN!!", 0
MSG_CPUWIN:  DB "> CPU WIN!", 0
MSG_VS_SND:  DB "> ATTACK!!", 0
MSG_VS_CAN:  DB "> CANCEL!!", 0
MSG_VS_INC:  DB "> INCOMING!", 0
MSG_NEWREC:  DB "> NEW RECORD!", 0
MSG_RETRY_H: DB "> NICE TRY!", 0
MSG_GO2:     DB "> SP:GO Q:MNU", 0
MSG_PINCH:   DB "> DANGER!!", 0

{psg_music_asm}

TITLE_MOSAIC:
{title_mosaic_asm}

TET_SHAPES:
{shape_asm}

KICK_JLSTZ:
{kick_jlstz_asm}

KICK_I:
{kick_i_asm}

    ORG $9000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $9200
DATA_BLK10:
    INCBIN "build/assets/sc5_blocks10.bin"
    ORG $9500
DATA_BLK8:
    INCBIN "build/assets/sc5_blocks8_v3b.bin"
    ORG $9800
DATA_TITLE_BANNER:
    INCBIN "build/assets/sc5_title_banner.bin"
"""

def build():
    os.makedirs(os.path.join(BASE_DIR, "build"), exist_ok=True)
    src = make_tetris_v3b_sc5_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_tetris_v3b_sc5.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_tetris_v3b_sc5.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    code_end = syms["KICK_I"] + 80
    actual = (code_end - 0x4000) + 512 + 550 + 384 + 8192
    print(f"Built pj06_tetris_v3b_sc5.rom (V3b MSX2 SC5 + VS CPU): {len(rom)}B (payload {actual}B / 32768B = {actual/32768*100:.1f}%)")

if __name__ == "__main__":
    build()
