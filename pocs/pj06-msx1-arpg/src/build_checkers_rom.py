#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#15) — CHECKERS / AMERICAN DRAUGHTS (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Authentic 8x8 American Checkers on TMS9918A SCREEN 2 (32KB Flat ROM):
  - Luxury 16x16 (2x2 tile) Maple & Emerald 8x8 board with glossy Crimson Red & Ivory White discs and
    Royal Yellow-Crowned 'K' Kings — ZERO TMS9918A color clash!
  - 100% Authentic American Draughts Rules:
      * Diagonal movement (Men forward only, Kings 4-way!)
      * Strict Mandatory Capture (Forced Jump) enforcement with Yellow Jump-Target highlights!
      * Full Multi-Jump Chains (Double/Triple jumps locked to the jumping piece, for BOTH Player & CPU!)
      * Back-Row King Promotion (with crowning fanfare & turn-end rule!)
      * Win by capturing all opponent pieces OR leaving opponent with zero legal moves!
  - Smart Tactical CPU AI with 1-ply Capture Safety Lookahead (avoids hanging pieces!), Chain-Jump bonus,
    King Promotion priority & Back-Row Home Defense!
  - High-Density 60-Column Proportional Slim Font (DATA_FONT_SLIM) for HUD, Rules Sidebar, Match Score,
    Move Log & Hovered Square Inspector!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_checkers_z80():
    return """; PJ06 #9-15 CHECKERS / AMERICAN DRAUGHTS — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; Board cell encoding (64B at $C000, sq = r*8 + c, r=0..7, c=0..7):
;   0 = Empty
;   1 = Player Red Man   (moves UP, dr=-1)
;   2 = Player Red King  (moves 4-way)
;   3 = CPU White Man    (moves DOWN, dr=+1)
;   4 = CPU White King   (moves 4-way)
RAM_BOARD   EQU $C000   ; 64B Checkerboard

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_U     EQU $D005
V_KEY_D     EQU $D006
V_KEY_ACT   EQU $D007
V_KEY_RST   EQU $D008
V_OLD_ACT   EQU $D009
V_OLD_RST   EQU $D00A
V_REP_TMR   EQU $D00B

; Game State: 0=PLAYER_TURN, 1=CPU_WAIT, 2=GAME_OVER
G_STATE     EQU $D010
G_CUR_R     EQU $D011   ; 0..7
G_CUR_C     EQU $D012   ; 0..7
G_SEL_SQ    EQU $D013   ; $FF=none, else 0..63
G_CHAIN_SQ  EQU $D014   ; $FF=none, else square locked in multi-jump chain!
G_MUST_JUMP EQU $D015   ; 1 if current side has mandatory jump!
G_TURN      EQU $D016   ; Turn counter (1..255)
G_R_MEN     EQU $D017
G_R_KNG     EQU $D018
G_W_MEN     EQU $D019
G_W_KNG     EQU $D01A
G_CAPTURED  EQU $D01B   ; Total pieces captured by Player
G_WIN_SIDE  EQU $D01C   ; 1=Red (Player) Win, 2=White (CPU) Win
G_CPU_TMR   EQU $D01D   ; CPU beat timer
G_BANNER    EQU $D01E   ; 0=your_turn, 1=must_jump, 2=chain_jump, 3=crowned, 4=cpu_turn, 5=win, 6=lose, 7=err_jump
G_LAST_TYPE EQU $D01F   ; 0=none, 1=red_mv, 2=red_jmp, 3=wht_mv, 4=wht_jmp
G_LAST_FR   EQU $D020
G_LAST_TO   EQU $D021
G_LAST_MID  EQU $D022

; Move / AI Scratch
MV_FR       EQU $D024
MV_TO       EQU $D025
MV_MID      EQU $D026
AI_BEST_SC  EQU $D028
AI_BEST_FR  EQU $D029
AI_BEST_TO  EQU $D02A
AI_BEST_MD  EQU $D02B
AI_BEST_ISJ EQU $D02C
AI_CUR_FR   EQU $D02D
AI_CUR_TO   EQU $D02E
AI_CUR_MD   EQU $D02F
AI_SAV_FR   EQU $D030
AI_SAV_MD   EQU $D031
AI_SAV_TO   EQU $D032
AI_IS_JMP   EQU $D033
TMP_0       EQU $D034
TMP_1       EQU $D035
TMP_2       EQU $D036
TMP_3       EQU $D037
TMP_4       EQU $D038
SFX_TMR     EQU $D03E
SFX_TYPE    EQU $D03F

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

    ; Upload 48 Checkers BG tiles (384B) to Bank 0, 1, 2 (tiles 128..255 FREE in ALL 3 banks!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 384
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD A, $73
    LD (V_RNG), A
    LD A, $A9
    LD (V_RNG2), A

    CALL CK_INIT_STATIC_SLIM
    CALL CK_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL CK_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL CK_CHECK_RESET
    CALL CK_TICK_STATE
    CALL CK_BUILD_SAT
    CALL CK_PSG_UPDATE
    JP MAIN_LOOP

; 4 Diagonal Direction Offsets: 0=UL(-1,-1), 1=UR(-1,+1), 2=DL(+1,-1), 3=DR(+1,+1)
DIAG_DR: DB $FF, $FF, $01, $01
DIAG_DC: DB $FF, $01, $FF, $01

; ============================================================================
; Pre-render Static 60-Col Slim Font Sidebar (Rules) & Control Guide
; ============================================================================
CK_INIT_STATIC_SLIM:
    ; Bank 0 Right Sidebar (11 tiles = 88B each, rows 2..7 -> tiles 128..193)
    LD HL, STR_SB_0
    LD DE, VRAM_PGT0 + 128*8
    LD BC, 88
    LD A, $B1               ; Yellow: RULES:
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_1
    LD DE, VRAM_PGT0 + 139*8
    LD BC, 88
    LD A, $F1               ; White: MOVE DIAGONALLY
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_2
    LD DE, VRAM_PGT0 + 150*8
    LD BC, 88
    LD A, $31               ; Green: JUMPS MANDATORY!
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_3
    LD DE, VRAM_PGT0 + 161*8
    LD BC, 88
    LD A, $31               ; Green: MULTI-JUMP CHAIN
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_4
    LD DE, VRAM_PGT0 + 172*8
    LD BC, 88
    LD A, $B1               ; Yellow: BACK ROW = KING
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_5
    LD DE, VRAM_PGT0 + 183*8
    LD BC, 88
    LD A, $71               ; Cyan: KINGS MOVE 4-WAY
    CALL SLIM_PUT_LABEL

    ; Bank 1 Static Headers: Row 8 (128..138) "MATCH SCORE:" & Row 14 (194..204) "STATUS:"
    LD HL, STR_SB_6
    LD DE, VRAM_PGT1 + 128*8
    LD BC, 88
    LD A, $B1
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_7
    LD DE, VRAM_PGT1 + 194*8
    LD BC, 88
    LD A, $B1
    CALL SLIM_PUT_LABEL

    ; Bank 2 Row 23 (tiles 224..255): Static Control Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    RET

SLIM_PUT_LABEL:
    PUSH AF
    PUSH BC
    PUSH DE
    PUSH HL
    CALL SLIM_CLEAR_ROW
    POP HL
    LD B, 2
    CALL SLIM_DRAW_STR
    POP DE
    POP BC
    POP AF
    JP SLIM_UPLOAD_N

; ============================================================================
; New Checkers Match Init (12 Red Men vs 12 White Men on Dark Squares!)
; ============================================================================
CK_NEW_GAME:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 63
    LD (HL), 0
    LDIR

    LD B, 0                 ; r = 0..7
.ng_r:
    LD C, 0                 ; c = 0..7
.ng_c:
    LD A, B
    ADD A, C
    AND 1
    JR Z, .ng_n             ; light square -> always empty
    LD A, B
    CP 3
    JR C, .ng_w             ; rows 0..2 -> White Man (3)
    CP 5
    JR C, .ng_n             ; rows 3..4 -> empty
    LD D, 1                 ; rows 5..7 -> Red Man (1)
    JR .ng_p
.ng_w:
    LD D, 3
.ng_p:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A
    LD A, D
    LD HL, RAM_BOARD
    LD D, 0
    ADD HL, DE
    LD (HL), A
.ng_n:
    INC C
    LD A, C
    CP 8
    JR C, .ng_c
    INC B
    LD A, B
    CP 8
    JR C, .ng_r

    XOR A
    LD (G_STATE), A         ; 0 = PLAYER_TURN
    LD (G_MUST_JUMP), A
    LD (G_CAPTURED), A
    LD (G_WIN_SIDE), A
    LD (G_BANNER), A
    LD (G_LAST_TYPE), A
    LD A, 1
    LD (G_TURN), A
    LD A, 5
    LD (G_CUR_R), A
    LD A, 2
    LD (G_CUR_C), A
    LD A, $FF
    LD (G_SEL_SQ), A
    LD (G_CHAIN_SQ), A

    CALL CK_COUNT_PIECES
    CALL CK_RENDER_FULL
    RET

CK_COUNT_PIECES:
    XOR A
    LD (G_R_MEN), A
    LD (G_R_KNG), A
    LD (G_W_MEN), A
    LD (G_W_KNG), A
    LD HL, RAM_BOARD
    LD B, 64
.cp_l:
    LD A, (HL)
    CP 1
    JR NZ, .c2
    LD A, (G_R_MEN)
    INC A
    LD (G_R_MEN), A
    JR .cn
.c2: CP 2
    JR NZ, .c3
    LD A, (G_R_KNG)
    INC A
    LD (G_R_KNG), A
    JR .cn
.c3: CP 3
    JR NZ, .c4
    LD A, (G_W_MEN)
    INC A
    LD (G_W_MEN), A
    JR .cn
.c4: CP 4
    JR NZ, .cn
    LD A, (G_W_KNG)
    INC A
    LD (G_W_KNG), A
.cn:
    INC HL
    DJNZ .cp_l
    RET

; ============================================================================
; Authentic Checkers Rule Engine (Jumps, Chains, Quiet Moves, Legality!)
; ============================================================================
; Check if piece at square B (0..63) can jump in direction D (0..3)!
;   Returns A = 1 if legal jump (with E = dst_sq, C = mid_sq), else A = 0!
;   Preserves B, D!
CHECK_JUMP_DIR:
    PUSH BC
    PUSH DE
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)              ; piece (1..4)
    OR A
    JP Z, .cj_no
    LD (TMP_0), A           ; mover piece

    ; Check direction D is valid for piece type TMP_0!
    POP DE
    PUSH DE
    LD A, (TMP_0)
    CP 1                    ; Red Man -> dirs 0,1 only
    JR NZ, .cj_w
    LD A, D
    CP 2
    JP NC, .cj_no
    JR .cj_geo
.cj_w:
    CP 3                    ; White Man -> dirs 2,3 only
    JR NZ, .cj_geo          ; Kings (2,4) allow all 4 dirs!
    LD A, D
    CP 2
    JP C, .cj_no

.cj_geo:
    ; Extract r = B >> 3, c = B & 7
    LD A, B
    AND 7
    LD C, A                 ; C = c
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A                 ; B = r

    ; Look up dr = DIAG_DR[D], dc = DIAG_DC[D]
    LD E, D
    LD D, 0
    LD HL, DIAG_DR
    ADD HL, DE
    LD A, (HL)
    LD (TMP_1), A           ; dr
    LD HL, DIAG_DC
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A           ; dc

    ; Check dst_r = r + 2*dr in 0..7 and dst_c = c + 2*dc in 0..7!
    LD A, (TMP_1)
    ADD A, A
    ADD A, B
    CP 8
    JP NC, .cj_no
    LD (TMP_3), A           ; dst_r
    LD A, (TMP_2)
    ADD A, A
    ADD A, C
    CP 8
    JP NC, .cj_no
    LD (TMP_4), A           ; dst_c

    ; Compute dst_sq = dst_r*8 + dst_c -> must be EMPTY (0)!
    LD A, (TMP_3)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, TMP_4
    OR (HL)
    LD E, A                 ; E = dst_sq
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JP NZ, .cj_no           ; destination occupied!

    ; Compute mid_sq = (r+dr)*8 + (c+dc) -> must be ENEMY piece!
    LD A, (TMP_1)
    ADD A, B                ; mid_r
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, TMP_2
    ADD A, (HL)             ; wait: add c + dc!
    ; Careful: A = mid_r*8; compute mid_c = C + TMP_2!
    LD A, (TMP_2)
    ADD A, C
    LD H, A                 ; H = mid_c
    LD A, (TMP_1)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR H                    ; A = mid_sq
    LD C, A                 ; C = mid_sq
    PUSH DE                 ; save E=dst_sq
    LD E, C
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)              ; mid piece
    POP DE
    OR A
    JP Z, .cj_no            ; mid empty -> cannot jump!
    ; Enemy check: mover in {1,2} -> mid must be in {3,4}; mover in {3,4} -> mid must be in {1,2}!
    LD H, A                 ; mid piece
    LD A, (TMP_0)
    CP 3
    JR C, .cj_mred
    ; Mover is White (3,4) -> mid must be Red (1,2)
    LD A, H
    CP 3
    JP NC, .cj_no
    JR .cj_yes
.cj_mred:
    ; Mover is Red (1,2) -> mid must be White (3,4)
    LD A, H
    CP 3
    JP C, .cj_no

.cj_yes:
    ; Return A=1, E=dst_sq, C=mid_sq (restore B, D cleanly!)
    LD A, E                 ; save dst_sq
    LD H, C                 ; save mid_sq
    POP DE                  ; restore D
    POP BC                  ; restore B
    LD E, A                 ; E = dst_sq
    LD C, H                 ; C = mid_sq
    LD A, 1
    RET

.cj_no:
    POP DE
    POP BC
    XOR A
    RET

; Check if piece at square A (0..63) has ANY legal jump -> A=1/0 (preserves BC!)
PIECE_HAS_JUMP:
    PUSH BC
    PUSH DE
    LD B, A
    LD D, 0
.ph_l:
    CALL CHECK_JUMP_DIR
    OR A
    JR NZ, .ph_y
    INC D
    LD A, D
    CP 4
    JR C, .ph_l
    POP DE
    POP BC
    XOR A
    RET
.ph_y:
    POP DE
    POP BC
    LD A, 1
    RET

; Check if side A (0=Red, 1=White) has ANY mandatory jump -> A=1/0
SIDE_HAS_JUMP:
    LD (TMP_4), A           ; save owner? Careful: CHECK_JUMP_DIR uses TMP_4! Use stack/B!
    LD C, A                 ; C = owner (0=Red, 1=White)
    LD B, 0                 ; sq = 0..63
.sh_l:
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .sh_n
    CALL PIECE_MATCHES_OWNER_C
    JR Z, .sh_n
    LD A, B
    CALL PIECE_HAS_JUMP
    OR A
    RET NZ
.sh_n:
    INC B
    LD A, B
    CP 64
    JR C, .sh_l
    XOR A
    RET

; Helper: Z=0 (NZ) if piece A (1..4) belongs to owner C (0=Red, 1=White), else Z=1!
PIECE_MATCHES_OWNER_C:
    LD D, A
    LD A, C
    OR A
    JR NZ, .pm_w
    LD A, D
    CP 3
    JR C, .pm_y
    XOR A
    RET
.pm_w:
    LD A, D
    CP 3
    JR NC, .pm_y
    XOR A
    RET
.pm_y:
    LD A, 1
    OR A
    RET

; Check if side A (0=Red, 1=White) has ANY legal move (jump OR quiet) -> A=1/0
SIDE_HAS_MOVE:
    PUSH AF
    CALL SIDE_HAS_JUMP
    OR A
    JR Z, .sm_q
    POP AF
    LD A, 1
    RET
.sm_q:
    POP AF
    LD C, A                 ; C = owner
    LD B, 0                 ; sq = 0..63
.sm_l:
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .sm_n
    CALL PIECE_MATCHES_OWNER_C
    JR Z, .sm_n
    ; Check 4 quiet dirs for piece at sq B!
    LD D, 0
.sm_d:
    PUSH BC
    PUSH DE
    CALL CHECK_QUIET_DIR    ; -> A=1 if quiet move legal!
    POP DE
    POP BC
    OR A
    RET NZ
    INC D
    LD A, D
    CP 4
    JR C, .sm_d
.sm_n:
    INC B
    LD A, B
    CP 64
    JR C, .sm_l
    XOR A
    RET

; Check if piece at sq B can make a 1-step quiet move in dir D (0..3) -> A=1 (E=dst_sq) or 0!
CHECK_QUIET_DIR:
    ; Save D on stack
    PUSH DE
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .cq_no
    LD H, A                 ; piece (1..4)
    POP DE
    PUSH DE
    ; Check dir validity
    LD A, H
    CP 1
    JR NZ, .cq_w
    LD A, D
    CP 2
    JR NC, .cq_no
    JR .cq_g
.cq_w:
    CP 3
    JR NZ, .cq_g
    LD A, D
    CP 2
    JR C, .cq_no
.cq_g:
    LD A, B
    AND 7
    LD C, A                 ; c
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A                 ; r
    LD E, D
    LD D, 0
    LD HL, DIAG_DR
    ADD HL, DE
    LD A, (HL)
    ADD A, B
    CP 8
    JR NC, .cq_no
    LD B, A                 ; dst_r
    LD HL, DIAG_DC
    ADD HL, DE
    LD A, (HL)
    ADD A, C
    CP 8
    JR NC, .cq_no
    LD C, A                 ; dst_c
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A                 ; dst_sq
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .cq_no
    LD A, E
    POP DE
    LD E, A                 ; return E = dst_sq!
    LD A, 1
    RET
.cq_no:
    POP DE
    XOR A
    RET

; Validate move (MV_FR -> MV_TO) respecting G_MUST_JUMP & G_CHAIN_SQ!
;   Returns A = 0 (illegal), 1 (quiet legal), 2 (jump legal, MV_MID set)!
IS_MOVE_LEGAL:
    LD A, (MV_FR)
    LD B, A
    ; 1) Try all 4 jump directions first!
    LD D, 0
.im_jl:
    CALL CHECK_JUMP_DIR     ; -> A=1, E=dst, C=mid
    OR A
    JR Z, .im_jn
    LD A, (MV_TO)
    CP E
    JR NZ, .im_jn
    LD A, C
    LD (MV_MID), A
    LD A, 2                 ; LEGAL JUMP!
    RET
.im_jn:
    INC D
    LD A, D
    CP 4
    JR C, .im_jl

    ; 2) If G_MUST_JUMP != 0 OR G_CHAIN_SQ != $FF -> Quiet moves are ILLEGAL!
    LD A, (G_MUST_JUMP)
    OR A
    JR NZ, .im_no
    LD A, (G_CHAIN_SQ)
    CP $FF
    JR NZ, .im_no

    ; 3) Try all 4 quiet directions!
    LD A, (MV_FR)
    LD B, A
    LD D, 0
.im_ql:
    PUSH BC
    PUSH DE
    CALL CHECK_QUIET_DIR    ; -> A=1, E=dst
    LD H, E
    POP DE
    POP BC
    OR A
    JR Z, .im_qn
    LD A, (MV_TO)
    CP H
    LD A, 1
    RET Z
.im_qn:
    INC D
    LD A, D
    CP 4
    JR C, .im_ql
.im_no:
    XOR A
    RET

; ============================================================================
; Controls & Game State Machine (Player Turn, Multi-Jump Chain, CPU Turn)
; ============================================================================
CK_CHECK_RESET:
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL CK_NEW_GAME
    RET

CK_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, CK_ST_PLAYER
    CP 1
    JP Z, CK_ST_CPU
    ; State 2: GAME_OVER -> SPACE starts new match!
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL CK_NEW_GAME
    RET

CK_ST_PLAYER:
    ; 1) 8x8 Cursor Navigation
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .mv_d
    XOR A
    LD (V_REP_TMR), A
    JR .pl_act
.mv_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .mv_go
    DEC A
    LD (V_REP_TMR), A
    JR .pl_act
.mv_go:
    LD A, 6
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, (G_CUR_C)
    DEC A
    AND 7
    LD (G_CUR_C), A
    JR .mv_ok
.mv_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mv_u
    LD A, (G_CUR_C)
    INC A
    AND 7
    LD (G_CUR_C), A
    JR .mv_ok
.mv_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .mv_dn
    LD A, (G_CUR_R)
    DEC A
    AND 7
    LD (G_CUR_R), A
    JR .mv_ok
.mv_dn:
    LD A, (G_CUR_R)
    INC A
    AND 7
    LD (G_CUR_R), A
.mv_ok:
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_INSPECTOR_ROW

.pl_act:
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    ; Compute cur_sq = r*8 + c
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, G_CUR_C
    OR (HL)
    LD B, A                 ; B = cur_sq
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD C, (HL)              ; C = piece at cur_sq

    ; If clicking on a Red piece (1 or 2) AND NOT locked in G_CHAIN_SQ: select/deselect it!
    LD A, C
    CP 1
    JR Z, .pl_own
    CP 2
    JR NZ, .pl_dst
.pl_own:
    LD A, (G_CHAIN_SQ)
    CP $FF
    JP NZ, .pl_err          ; locked in multi-jump chain -> must click landing square!
    LD A, (G_SEL_SQ)
    CP B
    JR NZ, .pl_sel
    LD A, $FF
    LD (G_SEL_SQ), A
    LD A, 6
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET
.pl_sel:
    ; If G_MUST_JUMP == 1, ONLY allow selecting a piece that CAN jump!
    LD A, (G_MUST_JUMP)
    OR A
    JR Z, .pl_sok
    LD A, B
    CALL PIECE_HAS_JUMP
    OR A
    JR NZ, .pl_sok
    LD A, 7                 ; Flash "MUST JUMP WITH A JUMPING PIECE!"
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET
.pl_sok:
    LD A, B
    LD (G_SEL_SQ), A
    LD A, 1
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET

.pl_dst:
    LD A, (G_SEL_SQ)
    CP $FF
    JP Z, .pl_err
    LD (MV_FR), A
    LD A, B
    LD (MV_TO), A
    CALL IS_MOVE_LEGAL      ; -> 0=bad, 1=quiet, 2=jump (MV_MID set)
    OR A
    JP Z, .pl_err
    LD D, A                 ; D = 1 quiet / 2 jump

    ; Execute Red Move!
    LD A, (MV_FR)
    LD (G_LAST_FR), A
    LD E, A
    LD A, (MV_TO)
    LD (G_LAST_TO), A
    LD A, (MV_MID)
    LD (G_LAST_MID), A

    PUSH DE
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD C, (HL)              ; mover piece (1 or 2)
    LD (HL), 0
    LD A, (MV_TO)
    LD E, A
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), C
    POP DE

    ; Check King Promotion (Red Man 1 landing on r == 0 -> sq < 8)!
    LD B, 0                 ; B = just_crowned flag
    LD A, C
    CP 1
    JR NZ, .p_no_cr
    LD A, (MV_TO)
    CP 8
    JR NC, .p_no_cr
    LD A, 2                 ; RED KING!!
    LD (HL), A
    LD B, 1
.p_no_cr:
    LD A, D
    CP 2
    JR Z, .p_was_jmp

    ; Quiet Move completed -> end Player turn!
    LD A, 1
    LD (G_LAST_TYPE), A
    LD A, $FF
    LD (G_SEL_SQ), A
    LD (G_CHAIN_SQ), A
    LD A, B
    OR A
    JR Z, .p_s1
    LD A, 3
    LD (G_BANNER), A
    CALL PLAY_SFX
    JR .p_to_cpu
.p_s1:
    LD A, 4
    LD (G_BANNER), A
    LD A, 1
    CALL PLAY_SFX
    JR .p_to_cpu

.p_was_jmp:
    ; Remove captured White piece at MV_MID!
    PUSH BC
    LD A, (MV_MID)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 0
    LD HL, G_CAPTURED
    INC (HL)
    LD A, 2
    LD (G_LAST_TYPE), A
    POP BC

    ; If just crowned, turn ends immediately (American Draughts)!
    LD A, B
    OR A
    JR NZ, .p_cr_end

    ; Check if SAME piece at MV_TO has ANOTHER jump (Multi-Jump Chain!!)!
    LD A, (MV_TO)
    CALL PIECE_HAS_JUMP
    OR A
    JR Z, .p_j_end
    ; MULTI-JUMP CHAIN!! Lock selection on MV_TO & keep Player turn!
    LD A, (MV_TO)
    LD (G_SEL_SQ), A
    LD (G_CHAIN_SQ), A
    LD A, 1
    LD (G_MUST_JUMP), A
    LD A, 2                 ; "MULTI-JUMP CHAIN!!"
    LD (G_BANNER), A
    CALL CK_COUNT_PIECES
    LD A, 3
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET

.p_cr_end:
    LD A, 3                 ; Crowned King!
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
    JR .p_j_fin
.p_j_end:
    LD A, 4
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
.p_j_fin:
    LD A, $FF
    LD (G_SEL_SQ), A
    LD (G_CHAIN_SQ), A

.p_to_cpu:
    CALL CK_COUNT_PIECES
    ; Check if CPU (owner 1) has any legal moves left -> else Player Wins!
    LD A, 1
    CALL SIDE_HAS_MOVE
    OR A
    JP Z, PLAYER_WINS_CK
    ; Set CPU mandatory jump flag!
    LD A, 1
    CALL SIDE_HAS_JUMP
    LD (G_MUST_JUMP), A
    LD A, 1
    LD (G_STATE), A         ; CPU_WAIT
    LD A, 18
    LD (G_CPU_TMR), A
    CALL CK_RENDER_FULL
    RET

.pl_err:
    LD A, 2
    CALL PLAY_SFX
    RET

PLAYER_WINS_CK:
    LD A, 1
    LD (G_WIN_SIDE), A
    LD A, 2
    LD (G_STATE), A
    LD A, 5
    LD (G_BANNER), A
    LD A, $FF
    LD (G_SEL_SQ), A
    LD (G_CHAIN_SQ), A
    LD A, 4
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET

CPU_WINS_CK:
    LD A, 2
    LD (G_WIN_SIDE), A
    LD A, 2
    LD (G_STATE), A
    LD A, 6
    LD (G_BANNER), A
    LD A, $FF
    LD (G_SEL_SQ), A
    LD (G_CHAIN_SQ), A
    LD A, 2
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET

; ============================================================================
; State 1: Smart Tactical CPU Turn (With Mandatory Jumps, Chains & Safety Lookahead!)
; ============================================================================
CK_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    CALL CPU_PICK_BEST_MOVE
    LD A, (AI_BEST_SC)
    OR A
    JP Z, PLAYER_WINS_CK

    ; Execute CPU Move (AI_BEST_FR -> AI_BEST_TO, AI_BEST_ISJ, AI_BEST_MD)
    LD A, (AI_BEST_FR)
    LD (G_LAST_FR), A
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD C, (HL)              ; White piece (3 or 4)
    LD (HL), 0

    LD A, (AI_BEST_TO)
    LD (G_LAST_TO), A
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), C

    ; Check White King Promotion (White Man 3 landing on r == 7 -> sq >= 56)!
    LD B, 0                 ; just_crowned
    LD A, C
    CP 3
    JR NZ, .c_no_cr
    LD A, (AI_BEST_TO)
    CP 56
    JR C, .c_no_cr
    LD A, 4                 ; WHITE KING!
    LD (HL), A
    LD B, 1
.c_no_cr:
    LD A, (AI_BEST_ISJ)
    OR A
    JR Z, .c_quiet

    ; Jump! Remove captured Red piece at AI_BEST_MD!
    PUSH BC
    LD A, (AI_BEST_MD)
    LD (G_LAST_MID), A
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 0
    LD A, 4
    LD (G_LAST_TYPE), A
    POP BC

    ; If not just crowned, check if CPU has a follow-up Chain Jump!
    LD A, B
    OR A
    JR NZ, .c_end_turn
    LD A, (AI_BEST_TO)
    CALL PIECE_HAS_JUMP
    OR A
    JR Z, .c_end_turn
    ; CPU MULTI-JUMP CHAIN!! Pause 18 frames and jump again!
    LD A, (AI_BEST_TO)
    LD (G_CHAIN_SQ), A
    LD A, 1
    LD (G_MUST_JUMP), A
    LD A, 18
    LD (G_CPU_TMR), A
    CALL CK_COUNT_PIECES
    LD A, 2
    CALL PLAY_SFX
    CALL CK_RENDER_FULL
    RET

.c_quiet:
    LD A, 3
    LD (G_LAST_TYPE), A
    LD A, 6
    CALL PLAY_SFX
    JR .c_fin

.c_end_turn:
    LD A, 2
    CALL PLAY_SFX
.c_fin:
    LD A, $FF
    LD (G_CHAIN_SQ), A
    CALL CK_COUNT_PIECES

    ; Check if Player (owner 0) has any legal moves -> else CPU Wins!
    XOR A
    CALL SIDE_HAS_MOVE
    OR A
    JP Z, CPU_WINS_CK
    ; Check Player Mandatory Jump flag!
    XOR A
    CALL SIDE_HAS_JUMP
    LD (G_MUST_JUMP), A
    OR A
    JR Z, .p_norm_b
    LD A, 1                 ; "MANDATORY JUMP!"
    JR .p_set_b
.p_norm_b:
    XOR A                   ; "YOUR TURN!"
.p_set_b:
    LD (G_BANNER), A
    LD HL, G_TURN
    INC (HL)
    XOR A
    LD (G_STATE), A         ; PLAYER_TURN
    CALL CK_RENDER_FULL
    RET

; Tactical CPU Move Picker (Respects G_CHAIN_SQ & G_MUST_JUMP + Capture Safety Check!)
CPU_PICK_BEST_MOVE:
    XOR A
    LD (AI_BEST_SC), A
    LD B, 0                 ; sq = 0..63
.am_l:
    ; If locked in G_CHAIN_SQ, ONLY consider sq == G_CHAIN_SQ!
    LD A, (G_CHAIN_SQ)
    CP $FF
    JR Z, .am_nc
    CP B
    JP NZ, .am_nx
.am_nc:
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    CP 3
    JP C, .am_nx            ; not White (3 or 4)

    LD A, B
    LD (AI_CUR_FR), A

    ; Try Jumps in all 4 dirs!
    LD D, 0
.am_jl:
    CALL CHECK_JUMP_DIR     ; -> A=1, E=dst, C=mid
    OR A
    JR Z, .am_jn
    LD A, E
    LD (AI_CUR_TO), A
    LD A, C
    LD (AI_CUR_MD), A
    PUSH BC
    PUSH DE
    LD A, 1                 ; is_jump = 1
    CALL AI_SCORE_AND_KEEP
    POP DE
    POP BC
.am_jn:
    INC D
    LD A, D
    CP 4
    JR C, .am_jl

    ; If G_MUST_JUMP == 0 and G_CHAIN_SQ == $FF, also try Quiet Moves!
    LD A, (G_MUST_JUMP)
    OR A
    JR NZ, .am_nx
    LD A, (G_CHAIN_SQ)
    CP $FF
    JR NZ, .am_nx

    LD D, 0
.am_ql:
    PUSH BC
    PUSH DE
    CALL CHECK_QUIET_DIR    ; -> A=1, E=dst
    LD H, E
    POP DE
    POP BC
    OR A
    JR Z, .am_qn
    LD A, H
    LD (AI_CUR_TO), A
    PUSH BC
    PUSH DE
    XOR A                   ; is_jump = 0
    CALL AI_SCORE_AND_KEEP
    POP DE
    POP BC
.am_qn:
    INC D
    LD A, D
    CP 4
    JR C, .am_ql

.am_nx:
    INC B
    LD A, B
    CP 64
    JP C, .am_l
    RET

; Score candidate CPU move (AI_CUR_FR -> AI_CUR_TO, A=is_jump, AI_CUR_MD) with 1-ply safety!
AI_SCORE_AND_KEEP:
    LD (AI_IS_JMP), A           ; save is_jump
    ; Base score = 60 + RNG(0..5)
    CALL NEXT_RNG
    AND 5
    ADD A, 60
    LD B, A                 ; B = score

    ; Jump bonus (+60 for Man, +80 for King!)
    LD A, (AI_IS_JMP)
    OR A
    JR Z, .as_pos
    LD A, (AI_CUR_MD)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    CP 2                    ; Red King!
    LD A, 80
    JR Z, .as_jb
    LD A, 60
.as_jb:
    ADD A, B
    LD B, A

.as_pos:
    ; Crowning bonus (White Man 3 reaching r == 7 -> sq >= 56 -> +50!)
    LD A, (AI_CUR_FR)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    CP 3
    JR NZ, .as_c2
    LD A, (AI_CUR_TO)
    CP 56
    JR C, .as_adv
    LD A, B
    ADD A, 50
    LD B, A
    JR .as_c2
.as_adv:
    ; Keep back-row home guard (r == 0) unless jumping!
    LD A, (AI_CUR_FR)
    CP 8
    JR NC, .as_c1
    LD A, B
    SUB 10
    LD B, A
    JR .as_c2
.as_c1:
    LD A, B
    ADD A, 6
    LD B, A
.as_c2:
    ; Center column bonus (c = 2..5 -> +5)
    LD A, (AI_CUR_TO)
    AND 7
    CP 2
    JR C, .as_sim
    CP 6
    JR NC, .as_sim
    LD A, B
    ADD A, 5
    LD B, A

.as_sim:
    ; 1-Ply Simulation: temporarily apply move to check (1) chain jump & (2) Red counter-jump danger!
    LD A, (AI_CUR_FR)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (AI_SAV_FR), A
    LD (HL), 0

    LD A, (AI_IS_JMP)
    OR A
    JR Z, .as_nm
    LD A, (AI_CUR_MD)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (AI_SAV_MD), A
    LD (HL), 0
.as_nm:
    LD A, (AI_CUR_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (AI_SAV_FR)
    LD (HL), A

    ; If Jump -> check if follow-up chain jump available (+25)!
    LD A, (AI_IS_JMP)
    OR A
    JR Z, .as_thr
    PUSH BC
    LD A, (AI_CUR_TO)
    CALL PIECE_HAS_JUMP
    POP BC
    OR A
    JR Z, .as_thr
    LD A, B
    ADD A, 25
    LD B, A

.as_thr:
    ; Safety Check: can Red immediately jump our piece on AI_CUR_TO? (If yes -> -40 penalty!)
    PUSH BC
    XOR A                   ; Red owner (0)
    CALL SIDE_HAS_JUMP
    POP BC
    OR A
    JR Z, .as_rst
    LD A, B
    SUB 40
    JR NC, .as_sc
    LD A, 5
.as_sc:
    LD B, A

.as_rst:
    ; Restore board state cleanly!
    LD A, (AI_CUR_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 0
    LD A, (AI_IS_JMP)
    OR A
    JR Z, .as_r2
    LD A, (AI_CUR_MD)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (AI_SAV_MD)
    LD (HL), A
.as_r2:
    LD A, (AI_CUR_FR)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (AI_SAV_FR)
    LD (HL), A

    ; Keep if B > AI_BEST_SC!
    LD A, (AI_BEST_SC)
    CP B
    RET NC
    LD A, B
    LD (AI_BEST_SC), A
    LD A, (AI_CUR_FR)
    LD (AI_BEST_FR), A
    LD A, (AI_CUR_TO)
    LD (AI_BEST_TO), A
    LD A, (AI_CUR_MD)
    LD (AI_BEST_MD), A
    LD A, (AI_IS_JMP)
    LD (AI_BEST_ISJ), A
    RET

; ============================================================================
; Full-Screen 32x24 Checkers Renderer + 60-Col Slim Font!
; ============================================================================
CK_RENDER_FULL:
    ; 1) Clear PNT to Dark Emerald-Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 18, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 18*32
    LD DE, RAM_PNT + 18*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Vertical Gold Divider (col 18, Rows 2..17)
    LD B, 2
.vd_l:
    LD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 18
    ADD HL, DE
    LD (HL), 7
    INC B
    LD A, B
    CP 18
    JR C, .vd_l

    ; Assign Full-Width 60-Col Slim Font Strips:
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 19*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 21*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; Assign Right Sidebar 11-Tile Strips (cols 20..30):
    ;   Bank 0 Rows 2..7 -> tiles 128..193 (6 x 11)
    LD HL, RAM_PNT + 2*32 + 20
    LD A, 128
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 3*32 + 20
    LD A, 139
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 4*32 + 20
    LD A, 150
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 5*32 + 20
    LD A, 161
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 6*32 + 20
    LD A, 172
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 7*32 + 20
    LD A, 183
    LD B, 11
    CALL FILL_SEQ_N
    ;   Bank 1 Rows 8..15 -> tiles 128..215 (8 x 11)
    LD HL, RAM_PNT + 8*32 + 20
    LD A, 128
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 9*32 + 20
    LD A, 139
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 10*32 + 20
    LD A, 150
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 11*32 + 20
    LD A, 161
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 12*32 + 20
    LD A, 172
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 13*32 + 20
    LD A, 183
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 14*32 + 20
    LD A, 194
    LD B, 11
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 15*32 + 20
    LD A, 205
    LD B, 11
    CALL FILL_SEQ_N

    ; Decorative Red King vs White King Championship Emblems at Rows 16..17 (cols 22..23 & 26..27)!
    LD A, 18
    LD (RAM_PNT + 16*32 + 22), A
    INC A
    LD (RAM_PNT + 16*32 + 23), A
    INC A
    LD (RAM_PNT + 17*32 + 22), A
    INC A
    LD (RAM_PNT + 17*32 + 23), A
    LD A, 26
    LD (RAM_PNT + 16*32 + 26), A
    INC A
    LD (RAM_PNT + 16*32 + 27), A
    INC A
    LD (RAM_PNT + 17*32 + 26), A
    INC A
    LD (RAM_PNT + 17*32 + 27), A

    ; Column Letters 'A'..'H' on Row 18 (cols 2,4,6,8,10,12,14,16)
    LD B, 0
.cl_l:
    LD A, B
    ADD A, A
    ADD A, 2
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 18*32
    ADD HL, DE
    LD A, B
    ADD A, 30               ; tiles 30..37 = 'A'..'H'
    LD (HL), A
    INC B
    LD A, B
    CP 8
    JR C, .cl_l

    ; 2) Render 8x8 Checkerboard (2x2 tiles per square, Rows 2..17, cols 2..17) + Row Digits '8'..'1'!
    LD B, 0                 ; r = 0..7
.bd_r:
    PUSH BC
    LD A, B
    ADD A, A
    ADD A, 2                ; top screen row = 2 + r*2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE
    ; Row digit '8'..'1' at col 1 (tiles 38..45)
    INC HL
    LD A, B
    ADD A, 38
    LD (HL), A
    INC HL                  ; col 2

    LD C, 0                 ; c = 0..7
.bd_c:
    PUSH BC
    PUSH HL
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD (TMP_0), A           ; sq = r*8+c
    ; Light or dark square?
    LD A, B
    ADD A, C
    AND 1
    JR NZ, .sq_dark
    LD A, 10                ; Light Maple square
    JR .draw_flat
.sq_dark:
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .sq_occ
    ; Empty dark square: highlight if legal destination for G_SEL_SQ!
    LD A, (G_STATE)
    OR A
    JR NZ, .sq_emp
    LD A, (G_SEL_SQ)
    CP $FF
    JR Z, .sq_emp
    LD (MV_FR), A
    LD A, (TMP_0)
    LD (MV_TO), A
    CALL IS_MOVE_LEGAL      ; -> 0=no, 1=quiet(12), 2=jump(13)!
    OR A
    JR Z, .sq_emp
    CP 2
    LD A, 13                ; Bright Yellow Jump Target!
    JR Z, .draw_flat
    LD A, 12                ; Bright Green Quiet Target!
    JR .draw_flat
.sq_emp:
    LD A, 11                ; Dark Emerald square
.draw_flat:
    POP HL
    LD (HL), A
    INC HL
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC HL
    LD (HL), A
    LD DE, -31
    ADD HL, DE
    JR .bd_cn

.sq_occ:
    ; Piece 1..4 -> base tiles 14, 18, 22, 26!
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 14
    POP HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, -31
    ADD HL, DE
.bd_cn:
    POP BC
    INC C
    LD A, C
    CP 8
    JP C, .bd_c

    POP BC
    INC B
    LD A, B
    CP 8
    JP C, .bd_r

    ; 3) Update All Dynamic 60-Col Slim Panels!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_SCORE_SIDEBAR
    CALL RENDER_BOTTOM_BANNERS
    CALL RENDER_INSPECTOR_ROW

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Dynamic 60-Col Slim Font Panels (Zero Color Bleed!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; col 0..7   (x=4):   CHECKERS (White  $F1)
    ; col 8..14  (x=64):  RED:12   (Red    $91)
    ; col 15..22 (x=120): WHT:12   (Cyan   $71)
    ; col 23..31 (x=184): TURN:001 (Yellow $B1)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_RED_L
    CALL APP_STR_DE
    LD A, (G_R_MEN)
    LD HL, G_R_KNG
    ADD A, (HL)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_WHT_L
    CALL APP_STR_DE
    LD A, (G_W_MEN)
    LD HL, G_W_KNG
    ADD A, (HL)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 120
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_TRN_L
    CALL APP_STR_DE
    LD A, (G_TURN)
    CALL APP_DEC3_A
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 184
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 7*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 15)*8
    LD BC, 8*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 23)*8
    LD BC, 9*8
    LD A, $B1
    CALL VDP_FILLVM
    EI
    RET

RENDER_SCORE_SIDEBAR:
    ; Bank 1 Rows 9..13 & 15 (11 tiles = 88B each!)
    ; Row 9 (139): "RED MEN:  XX"
    LD HL, STR_RM_L
    LD A, (G_R_MEN)
    LD DE, VRAM_PGT1 + 139*8
    LD C, $91
    CALL PUT_SB_STAT
    ; Row 10 (150): "RED KING: XX"
    LD HL, STR_RK_L
    LD A, (G_R_KNG)
    LD DE, VRAM_PGT1 + 150*8
    LD C, $B1
    CALL PUT_SB_STAT
    ; Row 11 (161): "WHT MEN:  XX"
    LD HL, STR_WM_L
    LD A, (G_W_MEN)
    LD DE, VRAM_PGT1 + 161*8
    LD C, $F1
    CALL PUT_SB_STAT
    ; Row 12 (172): "WHT KING: XX"
    LD HL, STR_WK_L
    LD A, (G_W_KNG)
    LD DE, VRAM_PGT1 + 172*8
    LD C, $71
    CALL PUT_SB_STAT
    ; Row 13 (183): "CAPTURED: XX"
    LD HL, STR_CP_L
    LD A, (G_CAPTURED)
    LD DE, VRAM_PGT1 + 183*8
    LD C, $31
    CALL PUT_SB_STAT

    ; Row 15 (205): Status Badge!
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    CP 2
    JR NZ, .sb_act
    LD A, (G_WIN_SIDE)
    CP 1
    LD HL, STR_ST_WIN
    LD C, $31
    JR Z, .sb_up
    LD HL, STR_ST_LOS
    LD C, $81
    JR .sb_up
.sb_act:
    CP 1
    JR NZ, .sb_pl
    LD HL, STR_ST_CPU
    LD C, $B1
    JR .sb_up
.sb_pl:
    LD A, (G_CHAIN_SQ)
    CP $FF
    JR Z, .sb_mj
    LD HL, STR_ST_CHN
    LD C, $B1
    JR .sb_up
.sb_mj:
    LD A, (G_MUST_JUMP)
    OR A
    LD HL, STR_ST_JMP
    LD C, $91
    JR NZ, .sb_up
    LD HL, STR_ST_YOU
    LD C, $31
.sb_up:
    PUSH BC
    LD B, 2
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT1 + 205*8
    LD A, C
    LD BC, 88
    CALL SLIM_UPLOAD_N
    RET

PUT_SB_STAT:
    PUSH BC
    PUSH DE
    PUSH AF
    PUSH HL
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    POP HL
    CALL APP_STR_DE
    POP AF
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    POP DE
    POP BC
    LD A, C
    LD BC, 88
    JP SLIM_UPLOAD_N

RENDER_BOTTOM_BANNERS:
    ; --- Row 19 (Bank 2 128..159): Primary Status / Jump / Win Banner ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_BANNER)
    OR A
    JR NZ, .b1
    LD HL, STR_BN_YOU
    LD C, $31
    JR .b_up
.b1: CP 1
    JR NZ, .b2
    LD HL, STR_BN_JMP
    LD C, $B1
    JR .b_up
.b2: CP 2
    JR NZ, .b3
    LD HL, STR_BN_CHN
    LD C, $B1
    JR .b_up
.b3: CP 3
    JR NZ, .b4
    LD HL, STR_BN_CRN
    LD C, $B1
    JR .b_up
.b4: CP 4
    JR NZ, .b5
    LD HL, STR_BN_CPU
    LD C, $71
    JR .b_up
.b5: CP 5
    JR NZ, .b6
    LD HL, STR_BN_WIN
    LD C, $31
    JR .b_up
.b6: CP 6
    JR NZ, .b7
    LD HL, STR_BN_LOS
    LD C, $91
    JR .b_up
.b7:
    LD HL, STR_BN_ERR
    LD C, $91
.b_up:
    PUSH BC
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 128*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N

    ; --- Row 20 (Bank 2 160..191): Last Move Log ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LAST_TYPE)
    OR A
    JR NZ, .lm_has
    LD HL, STR_LM_NONE
    CALL APP_STR_DE
    LD C, $E1
    JR .lm_up
.lm_has:
    CP 1
    JR NZ, .lm2
    LD HL, STR_LM_RMV
    LD C, $71
    JR .lm_ft
.lm2: CP 2
    JR NZ, .lm3
    LD HL, STR_LM_RJP
    LD C, $31
    JR .lm_ft
.lm3: CP 3
    JR NZ, .lm4
    LD HL, STR_LM_WMV
    LD C, $E1
    JR .lm_ft
.lm4:
    LD HL, STR_LM_WJP
    LD C, $91
.lm_ft:
    PUSH BC
    CALL APP_STR_DE
    LD A, (G_LAST_FR)
    CALL APP_SQ_DE
    LD HL, STR_ARROW
    CALL APP_STR_DE
    LD A, (G_LAST_TO)
    CALL APP_SQ_DE
    LD A, (G_LAST_TYPE)
    CP 2
    JR Z, .lm_cap
    CP 4
    JR NZ, .lm_dn
.lm_cap:
    LD HL, STR_TOOK
    CALL APP_STR_DE
    LD A, (G_LAST_MID)
    CALL APP_SQ_DE
    LD A, ')'
    LD (DE), A
    INC DE
.lm_dn:
    POP BC
.lm_up:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 160*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

; Row 21 (Bank 2 192..223): Live Hovered Square Inspector!
RENDER_INSPECTOR_ROW:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, G_CUR_C
    OR (HL)
    LD B, A                 ; B = cur_sq
    CALL APP_SQ_DE
    LD A, ':'
    LD (DE), A
    INC DE
    LD A, ' '
    LD (DE), A
    INC DE

    ; Look up RAM_BOARD[B] preserving DE!
    PUSH DE
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    POP DE
    OR A
    JR NZ, .ri_p
    LD A, (G_CUR_R)
    LD HL, G_CUR_C
    ADD A, (HL)
    AND 1
    LD HL, STR_IN_LGT
    LD C, $E1
    JR Z, .ri_a
    LD HL, STR_IN_DRK
    LD C, $71
    JR .ri_a
.ri_p:
    CP 1
    JR NZ, .ri2
    LD HL, STR_IN_RM
    LD C, $91
    JR .ri_chkj
.ri2: CP 2
    JR NZ, .ri3
    LD HL, STR_IN_RK
    LD C, $B1
    JR .ri_chkj
.ri3: CP 3
    JR NZ, .ri4
    LD HL, STR_IN_WM
    LD C, $F1
    JR .ri_a
.ri4:
    LD HL, STR_IN_WK
    LD C, $71
.ri_a:
    PUSH BC
    CALL APP_STR_DE
    POP BC
    JR .ri_up
.ri_chkj:
    PUSH BC
    CALL APP_STR_DE
    POP BC
    ; If Red piece can jump -> append " -- CAN JUMP!"
    PUSH BC
    PUSH DE
    LD A, B
    CALL PIECE_HAS_JUMP
    POP DE
    POP BC
    OR A
    JR Z, .ri_up
    PUSH BC
    LD HL, STR_CAN_JMP
    CALL APP_STR_DE
    POP BC
.ri_up:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 192*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

; Append algebraic coordinate "A-8".."H-1" for sq A (0..63) into (DE++)!
APP_SQ_DE:
    LD C, A
    AND 7
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD C, A
    LD A, '8'
    SUB C
    LD (DE), A
    INC DE
    RET

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

SLIM_UPLOAD_N:
    DI
    PUSH AF
    PUSH BC
    PUSH DE
    LD HL, RAM_SLIM
    CALL VDP_LDIRVM
    POP HL
    LD DE, $2000
    ADD HL, DE
    POP BC
    POP AF
    CALL VDP_FILLVM
    EI
    RET

SLIM_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SLIM_PLOT_CHAR
    POP HL
    INC HL
    JR SLIM_DRAW_STR

SLIM_PLOT_CHAR:
    SUB 32
    JR NC, .sp1
    XOR A
.sp1:
    CP 64
    JR C, .sp2
    XOR A
.sp2:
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
    LD A, B
    CP 248
    JR NC, .spd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD C, 1
    LD D, 6
.spr:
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
    LD A, B
    AND $F8
    ADD A, C
    LD E, A
    LD A, H
    LD H, RAM_SLIM / 256
    LD D, L
    LD L, E
    OR (HL)
    LD (HL), A
    LD A, D
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
    JR NC, .nr2
    LD A, E
    ADD A, 8
    LD L, A
    LD A, D
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .spr
    POP BC
.spd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    JR NC, .sp_ok
    LD A, 250
.sp_ok:
    LD B, A
    RET

APP_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APP_STR_DE

APP_DEC2_DE:
    LD B, '0'
.a2t: CP 10
    JR C, .a2o
    SUB 10
    INC B
    JR .a2t
.a2o:
    ADD A, '0'
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    LD (DE), A
    INC DE
    RET

APP_DEC3_A:
    LD B, '0'
.a3h: CP 100
    JR C, .a3t
    SUB 100
    INC B
    JR .a3h
.a3t:
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; ============================================================================
; Sprites: Selected Piece Frame (Solid Yellow) + Cursor Frame (Blink Cyan/Magenta)
;   Max 4 sprites per scanline -> 100% TMS9918A hardware safe!
; ============================================================================
CK_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JR Z, .sat_end

    ; 1) Selected Piece 16x16 Frame (Solid Bright Yellow $0B)
    LD A, (G_SEL_SQ)
    CP $FF
    JR Z, .sat_cur
    LD C, A
    AND 7
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A
    LD A, $0B
    CALL EMIT_16X16_FRAME

.sat_cur:
    ; 2) Cursor 16x16 Frame (Blink Cyan $07 <-> Magenta $0D)
    LD A, (G_CUR_C)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A
    LD A, (V_FRAME)
    AND 16
    LD A, $07
    JR Z, .sc1
    LD A, $0D
.sc1:
    CALL EMIT_16X16_FRAME

.sat_end:
    LD (HL), $D0
    RET

EMIT_16X16_FRAME:
    LD C, A
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL
    RET

CK_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 36
    OTIR
    RET

; ============================================================================
; Input, PSG Sound Effects, RNG, VDP & Slot Mapper
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_RST), A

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
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    BIT 7, A                ; Z
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    LD A, 4
    CALL SNSMAT
    BIT 7, A                ; R
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

CK_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
    ; SFX 2: Buzz / CPU capture
    LD A, 4
    LD E, $B0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $4A
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    ; Capture / Crown bright chime
    LD A, 4
    LD E, $2E
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    ; Victory arpeggio!
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $20
    JR .vg
.v2: LD E, $2B
    JR .vg
.v1: LD E, $38
.vg:
    LD A, 4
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
    LD E, $24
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
    CP 4
    JR Z, .stl
    LD A, 7
    LD (SFX_TMR), A
    RET
.stl:
    LD A, 18
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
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
    LD HL, V_RNG2
    ADD A, (HL)
    ADD A, 17
    LD (HL), A
    RET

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

; ============================================================================
; 60-Column Slim-Font Strings
; ============================================================================
STR_TITLE:     DB "CHECKERS", 0
STR_RED_L:     DB "RED:", 0
STR_WHT_L:     DB "WHT:", 0
STR_TRN_L:     DB "TURN:", 0

STR_SB_0:      DB "RULES:", 0
STR_SB_1:      DB "MOVE DIAGONALLY", 0
STR_SB_2:      DB "JUMPS MANDATORY!", 0
STR_SB_3:      DB "MULTI-JUMP CHAIN", 0
STR_SB_4:      DB "BACK ROW = KING", 0
STR_SB_5:      DB "KINGS MOVE 4-WAY", 0
STR_SB_6:      DB "MATCH SCORE:", 0
STR_SB_7:      DB "STATUS:", 0

STR_RM_L:      DB "RED MEN:  ", 0
STR_RK_L:      DB "RED KING: ", 0
STR_WM_L:      DB "WHT MEN:  ", 0
STR_WK_L:      DB "WHT KING: ", 0
STR_CP_L:      DB "CAPTURED: ", 0

STR_ST_YOU:    DB "YOUR TURN!", 0
STR_ST_JMP:    DB "MUST JUMP!", 0
STR_ST_CHN:    DB "CHAIN JUMP!", 0
STR_ST_CPU:    DB "CPU THINKING", 0
STR_ST_WIN:    DB "YOU WIN!!", 0
STR_ST_LOS:    DB "CPU WINS!", 0

STR_BN_YOU:    DB "YOUR TURN! SELECT A RED PIECE & MOVE DIAGONALLY!", 0
STR_BN_JMP:    DB "MANDATORY JUMP! CAPTURE AN ENEMY PIECE!", 0
STR_BN_CHN:    DB "MULTI-JUMP CHAIN!! CONTINUE JUMPING THIS PIECE!", 0
STR_BN_CRN:    DB "CROWNED KING!! ROYAL PROMOTION -- CPU TURN...", 0
STR_BN_CPU:    DB "CPU WHITE IS THINKING...", 0
STR_BN_WIN:    DB "VICTORY!! ALL WHITE PIECES DEFEATED! [SPACE] NEW", 0
STR_BN_LOS:    DB "DEFEAT! NO LEGAL MOVES LEFT -- [SPACE] RETRY", 0
STR_BN_ERR:    DB "FORCED JUMP RULE: PICK A PIECE THAT CAN JUMP!", 0

STR_LM_NONE:   DB "LAST: OPENING POSITION (RED MOVES FIRST)", 0
STR_LM_RMV:    DB "LAST: RED MOVED ", 0
STR_LM_RJP:    DB "LAST: RED JUMPED ", 0
STR_LM_WMV:    DB "LAST: CPU MOVED ", 0
STR_LM_WJP:    DB "LAST: CPU JUMPED ", 0
STR_ARROW:     DB " -> ", 0
STR_TOOK:      DB " (TOOK ", 0

STR_IN_LGT:    DB "LIGHT SQUARE (UNUSED)", 0
STR_IN_DRK:    DB "EMPTY DARK PLAYABLE SQUARE", 0
STR_IN_RM:     DB "YOUR RED CHECKER (MOVES UP)", 0
STR_IN_RK:     DB "YOUR RED KING (MOVES 4-WAY)", 0
STR_IN_WM:     DB "CPU WHITE CHECKER (MOVES DOWN)", 0
STR_IN_WK:     DB "CPU WHITE KING (MOVES 4-WAY)", 0
STR_CAN_JMP:   DB " -- CAN JUMP!", 0

STR_GUIDE:     DB "[ARW] MOVE  [SPACE] SELECT / MOVE  [R] NEW MATCH", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/checkers_assets/ck_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/checkers_assets/ck_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/checkers_assets/ck_pct.bin"
"""

def build_checkers():
    src = make_checkers_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_checkers.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_checkers.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_checkers.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_checkers()
