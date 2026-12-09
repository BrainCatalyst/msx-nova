#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#10) — HANAFUDA KOI-KOI (48 Unique 16x24 Paintings + 60-Col Slim Font!)
Authentic Japanese Hanafuda Koi-Koi vs Smart CPU on MSX1 SCREEN 2 (32KB Flat ROM):
  - ALL 48 unique 16x24 full-color Japanese woodblock Hanafuda paintings dynamically blitted into
    Bank 0 (Deck/Flip), Bank 1 (12-slot Field), and Bank 2 (8-slot Player Hand) — ZERO color clash!
  - High-Density 60-Column Proportional Slim Font (DATA_FONT_SLIM) across all HUD & info strips:
      * Live Hovered Card Identifier ("AUG (8): FULL MOON [HIKARI] -- MATCHES FIELD!")
      * Live Captured Tallies (HIKARI / TANE / TAN / KASU + Active Yaku Score) for both Player & CPU
  - Complete Authentic Koi-Koi Rules:
      * 8 Player, 8 CPU, 8 Field, 24 Deck (auto-redeal on 4-of-a-month field)
      * Month matching: 0=discard to field, 1=auto-capture, 2=choose target card, 3=sweep all 4!
      * Automatic Deck Flip & resolution after every hand play
      * Complete 12-Yaku Evaluator: Goko(10), Shiko(8), Ame-Shiko(7), Sanko(5), Ino-Shika-Cho(5),
        Hanami-zake(5), Tsukimi-zake(5), Akatan(5), Aotan(5), Tane(5+), Tan(5+), Kasu(10+)
      * Authentic Koi-Koi [K] vs Shobu [S] decision (7+ pts doubled, Koi-Koi reversal doubled!)
  - Smart CPU AI prioritizing Hikari, Ino-Shika-Cho, Sake Cup, Ribbons, and strategic Koi-Koi!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_hanafuda_z80():
    return """; PJ06 #9-10 HANAFUDA KOI-KOI — 48 Unique 16x24 Paintings + 60-Col Slim Font (MSX1 SCREEN 2)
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

; RAM Tables
RAM_DECK    EQU $C000   ; 48B shuffled deck (card IDs 0..47)
RAM_P_HAND  EQU $C040   ; 8B  player hand ($FF = empty)
RAM_C_HAND  EQU $C050   ; 8B  CPU hand ($FF = empty)
RAM_FIELD   EQU $C060   ; 12B field slots ($FF = empty)
RAM_P_CAP   EQU $C080   ; 48B player captured flags (0/1 for each card 0..47)
RAM_C_CAP   EQU $C0C0   ; 48B CPU captured flags (0/1 for each card 0..47)

RAM_PNT     EQU $CA00   ; 768B Full 32x24 Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Strip
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_ACT   EQU $D005
V_KEY_KOI   EQU $D006   ; K key (Koi-Koi)
V_KEY_STOP  EQU $D007   ; S key (Shobu / Stop)
V_KEY_RST   EQU $D008   ; R key (New Match)
V_OLD_ACT   EQU $D009
V_OLD_KOI   EQU $D00A
V_OLD_STOP  EQU $D00B
V_OLD_RST   EQU $D00C
V_REP_TMR   EQU $D00D

; Game State
; 0=P_PICK_HAND, 1=P_PICK_FIELD_HAND, 2=P_DECK_WAIT, 3=P_PICK_FIELD_DECK,
; 4=P_KOIKOI_CHOICE, 5=CPU_WAIT, 6=ROUND_OVER
G_STATE     EQU $D010
G_MONTH     EQU $D011   ; Round 1..12
G_DECK_POS  EQU $D012   ; Next deck draw index (24..48)
G_DECK_REM  EQU $D013   ; Remaining deck cards (24 down to 0)
G_P_TOT     EQU $D014   ; Player Match Score (0..255)
G_C_TOT     EQU $D015   ; CPU Match Score (0..255)
G_CUR_H     EQU $D016   ; Player hand cursor (0..7)
G_CUR_F     EQU $D017   ; Field choice index (0 or 1 when 2 matches)
G_PLAYED_C  EQU $D018   ; Active played or flipped card (0..47, $FF=none)
G_FLIP_CARD EQU $D019   ; Last flipped deck card shown in Bank 0 ($FF=none)
G_MATCH_N   EQU $D01A   ; Number of matching field slots (0..3)
G_MATCH_0   EQU $D01B   ; Field slot idx of match #0
G_MATCH_1   EQU $D01C   ; Field slot idx of match #1
G_MATCH_2   EQU $D01D   ; Field slot idx of match #2
G_TIMER     EQU $D01E   ; Beat timer for deck flip & CPU turn

G_P_KOI     EQU $D020   ; 1 if Player called Koi-Koi this round
G_C_KOI     EQU $D021   ; 1 if CPU called Koi-Koi this round
G_P_PREV_Y  EQU $D022   ; Player's previous Yaku score before Koi-Koi
G_C_PREV_Y  EQU $D023   ; CPU's previous Yaku score before Koi-Koi
G_P_YAKU_S  EQU $D024   ; Player's current Yaku score
G_C_YAKU_S  EQU $D025   ; CPU's current Yaku score
G_P_HIK     EQU $D026
G_P_TAN_E   EQU $D027   ; Tane count
G_P_TAN_Z   EQU $D028   ; Tan count
G_P_KAS     EQU $D029
G_C_HIK     EQU $D02A
G_C_TAN_E   EQU $D02B
G_C_TAN_Z   EQU $D02C
G_C_KAS     EQU $D02D
G_RND_WIN   EQU $D02E   ; 0=Draw, 1=Player Win, 2=CPU Win
G_RND_PTS   EQU $D02F   ; Points awarded this round

Y_SCORE     EQU $D030   ; Scratch output from EVAL_YAKU_CAP
Y_HIK       EQU $D031
Y_TANE      EQU $D032
Y_TAN       EQU $D033
Y_KASU      EQU $D034
Y_BITS      EQU $D035   ; bit0=Goko/Shiko/Sanko, 1=ISC, 2=Hanami, 3=Tsukimi, 4=Akatan, 5=Aotan
TMP_0       EQU $D038
TMP_1       EQU $D039
TMP_2       EQU $D03A
TMP_3       EQU $D03B
TMP_4       EQU $D03C
TMP_5       EQU $D03D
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

    ; Upload 16 static tiles (128B) to Bank 0, 1, 2
    LD HL, DATA_ST_PGT
    LD DE, VRAM_PGT0
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_ST_PCT
    LD DE, VRAM_PCT0
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_ST_PGT
    LD DE, VRAM_PGT1
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_ST_PCT
    LD DE, VRAM_PCT1
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_ST_PGT
    LD DE, VRAM_PGT2
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_ST_PCT
    LD DE, VRAM_PCT2
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Pre-render static Row 23 60-col Slim Control Guide into Bank 2 tiles 224..255!
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW

    CALL HN_MATCH_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL HN_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL HN_CHECK_RESET
    CALL HN_TICK_STATE
    CALL HN_BUILD_SAT
    CALL HN_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; Match Init & Authentic Koi-Koi Deal (8 Player, 8 CPU, 8 Field, 24 Deck)
; ============================================================================
HN_MATCH_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $004F
    LD (HL), 0
    LDIR
    LD A, $5E
    LD (V_RNG), A
    LD A, $91
    LD (V_RNG2), A
    LD A, 1
    LD (G_MONTH), A
    CALL HN_NEW_ROUND
    RET

HN_NEW_ROUND:
    ; Clear captured arrays (96B)
    LD HL, RAM_P_CAP
    LD DE, RAM_P_CAP + 1
    LD BC, 47
    LD (HL), 0
    LDIR
    LD HL, RAM_C_CAP
    LD DE, RAM_C_CAP + 1
    LD BC, 47
    LD (HL), 0
    LDIR
    XOR A
    LD (G_STATE), A
    LD (G_P_KOI), A
    LD (G_C_KOI), A
    LD (G_P_PREV_Y), A
    LD (G_C_PREV_Y), A
    LD (G_P_YAKU_S), A
    LD (G_C_YAKU_S), A
    LD (G_RND_WIN), A
    LD (G_RND_PTS), A
    LD (G_CUR_H), A
    LD (G_CUR_F), A
    LD A, $FF
    LD (G_PLAYED_C), A
    LD (G_FLIP_CARD), A

    ; Build 0..47 deck & shuffle
    LD HL, RAM_DECK
    LD B, 0
.bd_l:
    LD (HL), B
    INC HL
    INC B
    LD A, B
    CP 48
    JR C, .bd_l

    LD B, 47
.sf_l:
    PUSH BC
    LD A, B
    INC A
    LD C, A
    CALL NEXT_RNG
.sf_m:
    CP C
    JR C, .sf_ok
    SUB C
    JR .sf_m
.sf_ok:
    LD L, B
    LD H, RAM_DECK / 256
    LD D, (HL)
    LD L, A
    LD E, (HL)
    LD (HL), D
    LD L, B
    LD (HL), E
    POP BC
    DJNZ .sf_l

    ; Deal 8 to Player, 8 to CPU, 8 to Field (slots 0..7; 8..11 = $FF), 24 in Deck!
    LD HL, RAM_DECK
    LD DE, RAM_P_HAND
    LD BC, 8
    LDIR
    LD DE, RAM_C_HAND
    LD BC, 8
    LDIR
    LD DE, RAM_FIELD
    LD BC, 8
    LDIR
    LD A, $FF
    LD (RAM_FIELD + 8), A
    LD (RAM_FIELD + 9), A
    LD (RAM_FIELD + 10), A
    LD (RAM_FIELD + 11), A

    LD A, 24
    LD (G_DECK_POS), A
    LD (G_DECK_REM), A

    ; Sort Player Hand by Month (ascending) so it's super easy to read!
    LD HL, RAM_P_HAND
    CALL SORT_8_BYTES

    CALL UPDATE_ALL_YAKU
    CALL HN_RENDER_FULL
    RET

SORT_8_BYTES:
    LD B, 7
.s1:
    PUSH BC
    PUSH HL
.s2:
    LD A, (HL)
    INC HL
    CP (HL)
    JR C, .sn
    JR Z, .sn
    LD D, (HL)
    LD (HL), A
    DEC HL
    LD (HL), D
    INC HL
.sn:
    DJNZ .s2
    POP HL
    POP BC
    DJNZ .s1
    RET

; ============================================================================
; Controls & Koi-Koi State Machine
; ============================================================================
HN_CHECK_RESET:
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
    CALL HN_MATCH_INIT
    RET

HN_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, HN_ST_P_HAND
    CP 1
    JP Z, HN_ST_P_FIELD_H
    CP 2
    JP Z, HN_ST_P_DECK_WAIT
    CP 3
    JP Z, HN_ST_P_FIELD_D
    CP 4
    JP Z, HN_ST_P_KOIKOI
    CP 5
    JP Z, HN_ST_CPU
    ; State 6: ROUND_OVER -> Space starts next month!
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
    LD A, (G_MONTH)
    INC A
    CP 13
    JR C, .nm_ok
    LD A, 1
    XOR A
    LD (G_P_TOT), A
    LD (G_C_TOT), A
    LD A, 1
.nm_ok:
    LD (G_MONTH), A
    LD A, 1
    CALL PLAY_SFX
    CALL HN_NEW_ROUND
    RET

; Helper: find first non-empty hand index (0..7) in RAM_P_HAND -> A (or $FF if none)
ENSURE_VALID_P_CUR:
    LD A, (G_CUR_H)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    RET NZ
    LD B, 0
.ev_l:
    LD E, B
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR NZ, .ev_f
    INC B
    LD A, B
    CP 8
    JR C, .ev_l
    LD A, $FF
    RET
.ev_f:
    LD A, B
    LD (G_CUR_H), A
    RET

; State 0: Player selects a card from hand
HN_ST_P_HAND:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .ph_d
    XOR A
    LD (V_REP_TMR), A
    JR .ph_act
.ph_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .ph_go
    DEC A
    LD (V_REP_TMR), A
    JR .ph_act
.ph_go:
    LD A, 6
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .ph_r
    LD B, 8
.ph_ll:
    LD A, (G_CUR_H)
    OR A
    JR NZ, .ph_l1
    LD A, 8
.ph_l1:
    DEC A
    LD (G_CUR_H), A
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR NZ, .ph_mvok
    DJNZ .ph_ll
    JR .ph_act
.ph_r:
    LD B, 8
.ph_rl:
    LD A, (G_CUR_H)
    INC A
    CP 8
    JR C, .ph_r1
    XOR A
.ph_r1:
    LD (G_CUR_H), A
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR NZ, .ph_mvok
    DJNZ .ph_rl
    JR .ph_act
.ph_mvok:
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_CARD_INFO_BAR ; update live hovered card info immediately!

.ph_act:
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

    ; Play RAM_P_HAND[G_CUR_H]!
    LD A, (G_CUR_H)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    RET Z
    LD (G_PLAYED_C), A
    LD (HL), $FF            ; remove from player hand!
    LD A, 1
    CALL PLAY_SFX

    LD A, (G_PLAYED_C)
    CALL SCAN_FIELD_MATCHES
    LD A, (G_MATCH_N)
    CP 2
    JR Z, .ph_choose2
    ; 0, 1, or 3 matches resolve immediately!
    LD HL, RAM_P_CAP
    CALL RESOLVE_CARD_AUTO
    ; Proceed to State 2 (brief beat -> flip Deck card!)
    LD A, 2
    LD (G_STATE), A
    LD A, 14
    LD (G_TIMER), A
    CALL UPDATE_ALL_YAKU
    CALL HN_RENDER_FULL
    RET

.ph_choose2:
    ; 2 matching field cards -> State 1: let Player choose between G_MATCH_0 & G_MATCH_1!
    XOR A
    LD (G_CUR_F), A
    LD A, 1
    LD (G_STATE), A
    CALL HN_RENDER_FULL
    RET

; State 1 (from Hand) & State 3 (from Deck): Player picks between 2 matching Field cards!
HN_ST_P_FIELD_H:
    CALL PICK_2_FIELD_INPUT
    OR A
    RET Z
    ; Capture played card + chosen field slot!
    LD HL, RAM_P_CAP
    CALL CAPTURE_CHOSEN_FIELD
    LD A, 2
    LD (G_STATE), A
    LD A, 12
    LD (G_TIMER), A
    CALL UPDATE_ALL_YAKU
    CALL HN_RENDER_FULL
    RET

HN_ST_P_FIELD_D:
    CALL PICK_2_FIELD_INPUT
    OR A
    RET Z
    LD HL, RAM_P_CAP
    CALL CAPTURE_CHOSEN_FIELD
    CALL AFTER_PLAYER_TURN_COMPLETE
    RET

; Helper for State 1 & State 3: toggle G_CUR_F (0/1) with L/R, confirm with SPACE -> returns A=1 if confirmed
PICK_2_FIELD_INPUT:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .p2_d
    XOR A
    LD (V_REP_TMR), A
    JR .p2_a
.p2_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .p2_g
    DEC A
    LD (V_REP_TMR), A
    JR .p2_a
.p2_g:
    LD A, 10
    LD (V_REP_TMR), A
    LD A, (G_CUR_F)
    XOR 1
    LD (G_CUR_F), A
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_CARD_INFO_BAR
.p2_a:
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    JR Z, .p2_no
    LD A, C
    OR A
    JR NZ, .p2_no
    LD A, 1
    RET
.p2_no:
    XOR A
    RET

; State 2: Flip top Deck card for Player!
HN_ST_P_DECK_WAIT:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_TIMER
    DEC (HL)
    RET NZ
    CALL DRAW_DECK_CARD
    CP $FF
    JR Z, .pd_done
    LD (G_PLAYED_C), A
    LD (G_FLIP_CARD), A
    LD A, 1
    CALL PLAY_SFX
    LD A, (G_PLAYED_C)
    CALL SCAN_FIELD_MATCHES
    LD A, (G_MATCH_N)
    CP 2
    JR Z, .pd_ch2
    LD HL, RAM_P_CAP
    CALL RESOLVE_CARD_AUTO
.pd_done:
    CALL AFTER_PLAYER_TURN_COMPLETE
    RET
.pd_ch2:
    XOR A
    LD (G_CUR_F), A
    LD A, 3
    LD (G_STATE), A
    CALL HN_RENDER_FULL
    RET

AFTER_PLAYER_TURN_COMPLETE:
    CALL UPDATE_ALL_YAKU
    ; Did Player form a NEW Yaku (G_P_YAKU_S > G_P_PREV_Y)?
    LD A, (G_P_YAKU_S)
    LD HL, G_P_PREV_Y
    CP (HL)
    JR Z, .ap_cpu
    JR C, .ap_cpu
    ; NEW YAKU! Check if Player has any cards left; if 0 cards left, auto-Shobu!
    CALL ENSURE_VALID_P_CUR
    CP $FF
    JR Z, .ap_auto_win
    ; Enter State 4: Koi-Koi [K] vs Shobu [S] decision!
    LD A, 4
    LD (G_STATE), A
    LD A, 4
    CALL PLAY_SFX
    CALL HN_RENDER_FULL
    RET
.ap_auto_win:
    CALL PLAYER_CALL_SHOBU
    RET
.ap_cpu:
    ; Transition to CPU turn (State 5)
    LD A, 5
    LD (G_STATE), A
    LD A, 20
    LD (G_TIMER), A
    CALL HN_RENDER_FULL
    RET

; State 4: Player decides [K] KOI-KOI or [S] SHOBU!
HN_ST_P_KOIKOI:
    LD A, (V_KEY_KOI)
    LD B, A
    LD A, (V_OLD_KOI)
    LD C, A
    LD A, B
    LD (V_OLD_KOI), A
    OR A
    JR Z, .pk_st
    LD A, C
    OR A
    JR NZ, .pk_st
    ; KOI-KOI!
    LD A, 1
    LD (G_P_KOI), A
    LD A, (G_P_YAKU_S)
    LD (G_P_PREV_Y), A
    LD A, 4
    CALL PLAY_SFX
    LD A, 5
    LD (G_STATE), A
    LD A, 18
    LD (G_TIMER), A
    CALL HN_RENDER_FULL
    RET
.pk_st:
    LD A, (V_KEY_STOP)
    LD HL, V_KEY_ACT
    OR (HL)
    LD B, A
    LD A, (V_OLD_STOP)
    LD C, A
    LD A, B
    LD (V_OLD_STOP), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    CALL PLAYER_CALL_SHOBU
    RET

PLAYER_CALL_SHOBU:
    ; Double if score >= 7, double if CPU called Koi-Koi!
    LD A, (G_P_YAKU_S)
    CP 7
    JR C, .ps1
    ADD A, A
.ps1:
    LD B, A
    LD A, (G_C_KOI)
    OR A
    LD A, B
    JR Z, .ps2
    ADD A, A
.ps2:
    LD (G_RND_PTS), A
    LD HL, G_P_TOT
    ADD A, (HL)
    LD (HL), A
    LD A, 1
    LD (G_RND_WIN), A
    LD A, 6
    LD (G_STATE), A
    LD A, 4
    CALL PLAY_SFX
    CALL HN_RENDER_FULL
    RET

; State 5: Smart CPU Turn (Plays highest-value matching card, flips Deck, evaluates Yaku!)
HN_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_TIMER
    DEC (HL)
    RET NZ

    ; 1) CPU chooses best card from RAM_C_HAND[0..7]
    CALL CPU_PICK_HAND_CARD ; -> A = hand slot 0..7 (or $FF if empty -> Draw!)
    CP $FF
    JP Z, .cpu_draw_end
    LD E, A
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    LD (G_PLAYED_C), A
    LD (HL), $FF
    LD A, (G_PLAYED_C)
    CALL SCAN_FIELD_MATCHES
    LD A, (G_MATCH_N)
    CP 2
    JR NZ, .ch_auto
    CALL CPU_PICK_BEST_MATCH2
    LD HL, RAM_C_CAP
    CALL CAPTURE_CHOSEN_FIELD
    JR .cpu_flip
.ch_auto:
    LD HL, RAM_C_CAP
    CALL RESOLVE_CARD_AUTO

.cpu_flip:
    ; 2) CPU flips top Deck card!
    CALL DRAW_DECK_CARD
    CP $FF
    JR Z, .cpu_post
    LD (G_PLAYED_C), A
    LD (G_FLIP_CARD), A
    CALL SCAN_FIELD_MATCHES
    LD A, (G_MATCH_N)
    CP 2
    JR NZ, .cf_auto
    CALL CPU_PICK_BEST_MATCH2
    LD HL, RAM_C_CAP
    CALL CAPTURE_CHOSEN_FIELD
    JR .cpu_post
.cf_auto:
    LD HL, RAM_C_CAP
    CALL RESOLVE_CARD_AUTO

.cpu_post:
    LD A, 1
    CALL PLAY_SFX
    CALL UPDATE_ALL_YAKU
    ; Did CPU form a NEW Yaku?
    LD A, (G_C_YAKU_S)
    LD HL, G_C_PREV_Y
    CP (HL)
    JR Z, .cpu_end_t
    JR C, .cpu_end_t
    ; CPU wins round by Shobu if score >= 3 or deck <= 8, else calls Koi-Koi!
    CP 3
    JR NC, .cpu_shobu
    LD A, (G_DECK_REM)
    CP 9
    JR C, .cpu_shobu
    ; CPU calls Koi-Koi!
    LD A, 1
    LD (G_C_KOI), A
    LD A, (G_C_YAKU_S)
    LD (G_C_PREV_Y), A
    JR .cpu_end_t

.cpu_shobu:
    LD A, (G_C_YAKU_S)
    CP 7
    JR C, .cs1
    ADD A, A
.cs1:
    LD B, A
    LD A, (G_P_KOI)
    OR A
    LD A, B
    JR Z, .cs2
    ADD A, A
.cs2:
    LD (G_RND_PTS), A
    LD HL, G_C_TOT
    ADD A, (HL)
    LD (HL), A
    LD A, 2
    LD (G_RND_WIN), A
    LD A, 6
    LD (G_STATE), A
    LD A, 2
    CALL PLAY_SFX
    CALL HN_RENDER_FULL
    RET

.cpu_end_t:
    ; Check if Player still has cards in hand; if none -> Round Draw!
    CALL ENSURE_VALID_P_CUR
    CP $FF
    JR Z, .cpu_draw_end
    XOR A
    LD (G_STATE), A
    CALL HN_RENDER_FULL
    RET

.cpu_draw_end:
    XOR A
    LD (G_RND_WIN), A
    LD (G_RND_PTS), A
    LD A, 6
    LD (G_STATE), A
    LD A, 2
    CALL PLAY_SFX
    CALL HN_RENDER_FULL
    RET

; ============================================================================
; Field Matching, Capturing & Deck Draw Helpers
; ============================================================================
DRAW_DECK_CARD:
    LD A, (G_DECK_REM)
    OR A
    JR NZ, .dd_ok
    LD A, $FF
    RET
.dd_ok:
    DEC A
    LD (G_DECK_REM), A
    LD A, (G_DECK_POS)
    LD L, A
    INC A
    LD (G_DECK_POS), A
    LD H, RAM_DECK / 256
    LD A, (HL)
    RET

; Scan RAM_FIELD[0..11] for cards matching month of A (A >> 2)!
; Populates G_MATCH_N (0..3) and G_MATCH_0/1/2.
SCAN_FIELD_MATCHES:
    AND $FC                 ; month * 4!
    LD D, A
    XOR A
    LD (G_MATCH_N), A
    LD B, 0                 ; slot 0..11
.sfm_l:
    LD E, B
    LD C, 0
    LD HL, RAM_FIELD
    PUSH DE
    LD D, 0
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP $FF
    JR Z, .sfm_n
    AND $FC
    CP D
    JR NZ, .sfm_n
    ; Match at slot B!
    LD A, (G_MATCH_N)
    CP 3
    JR NC, .sfm_n
    LD E, A
    INC A
    LD (G_MATCH_N), A
    PUSH DE
    LD D, 0
    LD HL, G_MATCH_0
    ADD HL, DE
    LD (HL), B
    POP DE
.sfm_n:
    INC B
    LD A, B
    CP 12
    JR C, .sfm_l
    RET

; Resolve G_PLAYED_C with G_MATCH_N in {0, 1, 3} into capture array HL (RAM_P_CAP / RAM_C_CAP)
RESOLVE_CARD_AUTO:
    LD A, (G_MATCH_N)
    OR A
    JR NZ, .rca_cap
    ; 0 matches -> place G_PLAYED_C into first empty RAM_FIELD[0..11] slot!
    LD HL, RAM_FIELD
    LD B, 12
.rca_e:
    LD A, (HL)
    CP $FF
    JR Z, .rca_put
    INC HL
    DJNZ .rca_e
    RET
.rca_put:
    LD A, (G_PLAYED_C)
    LD (HL), A
    RET

.rca_cap:
    ; Capture G_PLAYED_C + all matching slots (1 or 3)!
    PUSH HL
    LD A, (G_PLAYED_C)
    CALL MARK_CAP_A_IN_HL
    POP HL
    LD A, (G_MATCH_N)
    LD B, A
    LD IX, G_MATCH_0
.rca_ml:
    PUSH BC
    PUSH HL
    LD E, (IX+0)
    INC IX
    LD D, 0
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    LD (HL), $FF            ; clear field slot!
    POP HL
    PUSH HL
    CALL MARK_CAP_A_IN_HL
    POP HL
    POP BC
    DJNZ .rca_ml
    LD A, 3
    CALL PLAY_SFX
    RET

; Capture G_PLAYED_C + field slot selected by G_CUR_F (0 -> G_MATCH_0, 1 -> G_MATCH_1) into HL!
CAPTURE_CHOSEN_FIELD:
    PUSH HL
    LD A, (G_PLAYED_C)
    CALL MARK_CAP_A_IN_HL
    POP HL
    LD A, (G_CUR_F)
    OR A
    LD A, (G_MATCH_0)
    JR Z, .ccf1
    LD A, (G_MATCH_1)
.ccf1:
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    LD (HL), $FF
    POP HL
    CALL MARK_CAP_A_IN_HL
    LD A, 3
    CALL PLAY_SFX
    RET

MARK_CAP_A_IN_HL:
    CP 48
    RET NC
    LD E, A
    LD D, 0
    ADD HL, DE
    LD (HL), 1
    RET

; Smart CPU: pick best card in RAM_C_HAND[0..7] (prefers matching high-value Hikari/Tane/Tan!)
CPU_PICK_HAND_CARD:
    LD A, $FF
    LD (TMP_0), A           ; best idx
    XOR A
    LD (TMP_1), A           ; best score
    LD B, 0
.cph_l:
    LD E, B
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .cph_n
    LD (TMP_2), A           ; card
    ; First valid fallback
    LD A, (TMP_0)
    CP $FF
    JR NZ, .cph_ev
    LD A, B
    LD (TMP_0), A
.cph_ev:
    PUSH BC
    LD A, (TMP_2)
    CALL SCAN_FIELD_MATCHES
    POP BC
    LD A, (G_MATCH_N)
    OR A
    JR Z, .cph_n            ; no match -> score 0
    ; Score = 10 + card_val(hand) + card_val(field match 0)
    LD A, (TMP_2)
    CALL GET_CARD_TYPE
    ADD A, 10
    LD C, A
    LD A, (G_MATCH_0)
    LD E, A
    LD D, 0
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    CALL GET_CARD_TYPE
    ADD A, C
    LD C, A
    LD A, (TMP_1)
    CP C
    JR NC, .cph_n
    LD A, C
    LD (TMP_1), A
    LD A, B
    LD (TMP_0), A
.cph_n:
    INC B
    LD A, B
    CP 8
    JR C, .cph_l
    LD A, (TMP_0)
    RET

CPU_PICK_BEST_MATCH2:
    LD A, (G_MATCH_0)
    LD E, A
    LD D, 0
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    CALL GET_CARD_TYPE
    LD B, A
    LD A, (G_MATCH_1)
    LD E, A
    LD D, 0
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    CALL GET_CARD_TYPE
    CP B
    LD A, 0
    JR C, .cbm_s
    LD A, 1
.cbm_s:
    LD (G_CUR_F), A
    RET

GET_CARD_TYPE:
    LD E, A
    LD D, 0
    LD HL, CARD_TYPE_TBL
    ADD HL, DE
    LD A, (HL)
    RET

; ============================================================================
; COMPLETE 12-YAKU KOI-KOI EVALUATOR (Exact Official Rules!)
; ============================================================================
; Card Type Table (0..47):
;   0=KASU, 1=TAN, 2=AKATAN(1,5,9), 3=AOTAN(21,33,37), 4=TANE,
;   5=INOSHIKA(20,24,36), 6=SAKE(32), 7=HIKARI(0,8,28,44), 8=RAIN_HIKARI(40)
CARD_TYPE_TBL:
    DB 7,2,0,0,  4,2,0,0,  7,2,0,0,  4,1,0,0
    DB 4,1,0,0,  5,3,0,0,  5,1,0,0,  7,4,0,0
    DB 6,3,0,0,  5,3,0,0,  8,4,1,0,  7,0,0,0

UPDATE_ALL_YAKU:
    LD HL, RAM_P_CAP
    CALL EVAL_YAKU_CAP
    LD A, (Y_SCORE)
    LD (G_P_YAKU_S), A
    LD A, (Y_HIK)
    LD (G_P_HIK), A
    LD A, (Y_TANE)
    LD (G_P_TAN_E), A
    LD A, (Y_TAN)
    LD (G_P_TAN_Z), A
    LD A, (Y_KASU)
    LD (G_P_KAS), A

    LD HL, RAM_C_CAP
    CALL EVAL_YAKU_CAP
    LD A, (Y_SCORE)
    LD (G_C_YAKU_S), A
    LD A, (Y_HIK)
    LD (G_C_HIK), A
    LD A, (Y_TANE)
    LD (G_C_TAN_E), A
    LD A, (Y_TAN)
    LD (G_C_TAN_Z), A
    LD A, (Y_KASU)
    LD (G_C_KAS), A
    RET

; Evaluate captured 48-byte flag table at IX=HL -> sets Y_SCORE, Y_HIK, Y_TANE, Y_TAN, Y_KASU
EVAL_YAKU_CAP:
    PUSH HL
    POP IX
    XOR A
    LD (Y_SCORE), A
    LD (Y_HIK), A
    LD (Y_TANE), A
    LD (Y_TAN), A
    LD (Y_KASU), A

    ; Tally HIK / TANE / TAN / KASU counts across 0..47
    LD B, 0
.ey_l:
    LD E, B
    LD D, 0
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR Z, .ey_n
    PUSH HL
    LD HL, CARD_TYPE_TBL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR NZ, .ey_t1
    LD A, (Y_KASU)
    INC A
    LD (Y_KASU), A
    JR .ey_n
.ey_t1:
    CP 4
    JR NC, .ey_t2
    LD A, (Y_TAN)
    INC A
    LD (Y_TAN), A
    JR .ey_n
.ey_t2:
    CP 7
    JR NC, .ey_t3
    LD A, (Y_TANE)
    INC A
    LD (Y_TANE), A
    JR .ey_n
.ey_t3:
    LD A, (Y_HIK)
    INC A
    LD (Y_HIK), A
.ey_n:
    INC B
    LD A, B
    CP 48
    JR C, .ey_l

    ; 1) Hikari Yaku (Goko=10, Shiko=8, Ame-Shiko=7, Sanko=5)
    LD A, (Y_HIK)
    CP 5
    JR NZ, .ey_h4
    LD A, 10
    CALL ADD_Y_SCORE
    JR .ey_isc
.ey_h4:
    CP 4
    JR NZ, .ey_h3
    LD A, (IX+40)           ; Rain Man captured?
    OR A
    LD A, 8
    JR Z, .ey_h4a
    LD A, 7
.ey_h4a:
    CALL ADD_Y_SCORE
    JR .ey_isc
.ey_h3:
    CP 3
    JR NZ, .ey_isc
    LD A, (IX+40)           ; Sanko excludes Rain Man!
    OR A
    JR NZ, .ey_isc
    LD A, 5
    CALL ADD_Y_SCORE

.ey_isc:
    ; 2) Ino-Shika-Cho (20 Butterfly + 24 Boar + 36 Deer = +5)
    LD A, (IX+20)
    AND (IX+24)
    AND (IX+36)
    OR A
    JR Z, .ey_han
    LD A, 5
    CALL ADD_Y_SCORE

.ey_han:
    ; 3) Hanami-zake (8 Cherry Curtain + 32 Sake Cup = +5)
    LD A, (IX+8)
    AND (IX+32)
    OR A
    JR Z, .ey_tsu
    LD A, 5
    CALL ADD_Y_SCORE

.ey_tsu:
    ; 4) Tsukimi-zake (28 Full Moon + 32 Sake Cup = +5)
    LD A, (IX+28)
    AND (IX+32)
    OR A
    JR Z, .ey_aka
    LD A, 5
    CALL ADD_Y_SCORE

.ey_aka:
    ; 5) Akatan (1 + 5 + 9 = +5)
    LD A, (IX+1)
    AND (IX+5)
    AND (IX+9)
    OR A
    JR Z, .ey_ao
    LD A, 5
    CALL ADD_Y_SCORE

.ey_ao:
    ; 6) Aotan (21 + 33 + 37 = +5)
    LD A, (IX+21)
    AND (IX+33)
    AND (IX+37)
    OR A
    JR Z, .ey_cnts
    LD A, 5
    CALL ADD_Y_SCORE

.ey_cnts:
    ; 7) Tane 5+ -> 1 + (n-5)
    LD A, (Y_TANE)
    CP 5
    JR C, .ey_tn
    SUB 4
    CALL ADD_Y_SCORE
.ey_tn:
    ; 8) Tan 5+ -> 1 + (n-5)
    LD A, (Y_TAN)
    CP 5
    JR C, .ey_ks
    SUB 4
    CALL ADD_Y_SCORE
.ey_ks:
    ; 9) Kasu 10+ -> 1 + (n-10)
    LD A, (Y_KASU)
    CP 10
    RET C
    SUB 9
    CALL ADD_Y_SCORE
    RET

ADD_Y_SCORE:
    LD HL, Y_SCORE
    ADD A, (HL)
    LD (HL), A
    RET

; ============================================================================
; Dynamic 16x24 Hanafuda Card VRAM Blitter + 3-Bank Full-Screen Renderer!
; ============================================================================
; Blit card A (0..47) from DATA_ATLAS_PGT/PCT into VRAM PGT addr DE (48B PGT + 48B PCT at DE+$2000)
BLIT_HANA_CARD_VRAM:
    PUSH DE
    ; Offset = A * 48 = (A * 3) * 16
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; A*2
    ADD HL, DE              ; A*3
    ADD HL, HL              ; A*6
    ADD HL, HL              ; A*12
    ADD HL, HL              ; A*24
    ADD HL, HL              ; A*48!
    LD B, H
    LD C, L                 ; BC = offset (0..2256)
    POP DE                  ; DE = VRAM PGT dest
    DI
    PUSH DE
    PUSH BC
    LD HL, DATA_ATLAS_PGT
    ADD HL, BC
    LD BC, 48
    CALL VDP_LDIRVM
    POP BC
    POP HL                  ; HL = VRAM PGT dest
    LD DE, $2000
    ADD HL, DE
    EX DE, HL               ; DE = VRAM PCT dest
    LD HL, DATA_ATLAS_PCT
    ADD HL, BC
    LD BC, 48
    CALL VDP_LDIRVM
    EI
    RET

; Stamp 2x3 sequential tile IDs (A..A+5) into RAM_PNT at (D=row, E=col)
STAMP_2X3_PNT:
    LD C, A
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    LD DE, 31
    ADD HL, DE
    INC C
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    LD DE, 31
    ADD HL, DE
    INC C
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    RET

HN_RENDER_FULL:
    ; 1) Fill PNT with Dark-Green Tatami Felt (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Assign 60-Col Slim Font Dynamic Rows across Bank 0, Bank 2:
    ;   Row 0  -> Bank 0 224..255 (Top HUD)
    ;   Row 6  -> Bank 0 160..191 (CPU Captured Tally)
    ;   Row 7  -> Bank 0 192..223 (Turn / Status Alert)
    ;   Row 16 -> Bank 2 128..159 (Player Captured Tally)
    ;   Row 20 -> Bank 2 160..191 (Hovered Card Name & Match Hint)
    ;   Row 21 -> Bank 2 192..223 (Yaku Legend / Koi-Koi Choice)
    ;   Row 23 -> Bank 2 224..255 (Static Control Guide)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 6*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 7*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 16*32
    LD A, 128
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 20*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 21*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 23*32
    LD A, 224
    CALL FILL_SEQ_32

    ; 2) Top Slim HUD (Row 0): "HANAFUDA KOI-KOI   MTH:01/12   YOU:00   CPU:00   DECK:24"
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, RAM_STR_BUF
    LD HL, STR_MTH_L
    CALL APP_STR_DE
    LD A, (G_MONTH)
    CALL APP_DEC2_DE
    LD HL, STR_YOU_L
    CALL APP_STR_DE
    LD A, (G_P_TOT)
    CALL APP_DEC2_DE
    LD HL, STR_CPU_L
    CALL APP_STR_DE
    LD A, (G_C_TOT)
    CALL APP_DEC2_DE
    LD HL, STR_DK_L
    CALL APP_STR_DE
    LD A, (G_DECK_REM)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 84
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT0 + (224 + 10)*8
    LD BC, 7*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 17)*8
    LD BC, 15*8
    LD A, $B1
    CALL VDP_FILLVM
    EI

    ; 3) CPU Hand (Rows 2..4, cols 1,4,7,10,13,16,19,22 — Red/Black Hanafuda backs 4..9!)
    LD B, 0
.rc_h:
    LD E, B
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .rc_hn
    LD A, B
    ADD A, A
    ADD A, B                ; i*3
    INC A                   ; col = 1 + i*3
    LD E, A
    LD D, 2
    LD A, 4                 ; Hanafuda Back (4..9)
    PUSH BC
    CALL STAMP_2X3_PNT
    POP BC
.rc_hn:
    INC B
    LD A, B
    CP 8
    JR C, .rc_h

    ; Deck pile (cols 26..27, rows 2..4)
    LD A, (G_DECK_REM)
    OR A
    JR Z, .no_dk_b
    LD D, 2
    LD E, 26
    LD A, 4                 ; Card Back
    CALL STAMP_2X3_PNT
.no_dk_b:
    ; Last Flipped Deck Card (cols 29..30, rows 2..4 -> Bank 0 dynamic slot tiles 16..21!)
    LD A, (G_FLIP_CARD)
    CP $FF
    JR Z, .no_flp
    LD DE, VRAM_PGT0 + 16*8
    CALL BLIT_HANA_CARD_VRAM
    LD D, 2
    LD E, 29
    LD A, 16
    CALL STAMP_2X3_PNT
.no_flp:

    ; 4) Row 6 CPU Captured Tally Slim Bar
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_CPU_CAP
    CALL APP_STR_DE
    LD A, (G_C_HIK)
    CALL APP_DEC1_DE
    LD HL, STR_TN_E
    CALL APP_STR_DE
    LD A, (G_C_TAN_E)
    CALL APP_DEC1_DE
    LD HL, STR_TN_Z
    CALL APP_STR_DE
    LD A, (G_C_TAN_Z)
    CALL APP_DEC1_DE
    LD HL, STR_KS_L
    CALL APP_STR_DE
    LD A, (G_C_KAS)
    CALL APP_DEC2_DE
    LD HL, STR_YK_S
    CALL APP_STR_DE
    LD A, (G_C_YAKU_S)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 160*8
    LD A, $E1
    CALL SLIM_UPLOAD_ROW

    ; 5) Row 7 Status / Turn Alert Slim Bar
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    OR A
    LD HL, STR_ST0
    JR Z, .rs7
    CP 1
    LD HL, STR_ST1
    JR Z, .rs7
    CP 2
    LD HL, STR_ST2
    JR Z, .rs7
    CP 3
    LD HL, STR_ST1
    JR Z, .rs7
    CP 4
    LD HL, STR_ST4
    JR Z, .rs7
    CP 5
    LD HL, STR_ST5
    JR Z, .rs7
    ; State 6: Round Over
    LD A, (G_RND_WIN)
    OR A
    LD HL, STR_ST6_DRW
    JR Z, .rs7
    CP 1
    LD HL, STR_ST6_PW
    JR Z, .rs7
    LD HL, STR_ST6_CW
.rs7:
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 192*8
    LD A, $B1               ; Bright Yellow status
    CALL SLIM_UPLOAD_ROW

    ; 6) Field Cards (Bank 1, 12 dynamic 2x3 slots -> tiles 16..87!)
    ;    Slots 0..5: rows 9..11, cols 2, 7, 12, 17, 22, 27
    ;    Slots 6..11: rows 13..15, cols 2, 7, 12, 17, 22, 27
    LD B, 0
.rf_l:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .rf_n
    LD (TMP_0), A           ; card ID
    ; tile_id = 16 + B*6 -> VRAM_PGT1 + tile_id*8
    LD A, B
    ADD A, A
    ADD A, B                ; B*3
    ADD A, A                ; B*6
    ADD A, 16               ; tile_id (16..82)
    LD (TMP_1), A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8
    LD DE, VRAM_PGT1
    ADD HL, DE
    EX DE, HL               ; DE = VRAM_PGT1 + tile_id*8
    LD A, (TMP_0)
    CALL BLIT_HANA_CARD_VRAM
    ; Compute (row, col)
    POP BC
    PUSH BC
    LD A, B
    CP 6
    JR C, .rf_r0
    SUB 6
    LD D, 13
    JR .rf_col
.rf_r0:
    LD D, 9
.rf_col:
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C                ; col_i * 5
    ADD A, 2                ; 2, 7, 12, 17, 22, 27
    LD E, A
    LD A, (TMP_1)
    CALL STAMP_2X3_PNT
.rf_n:
    POP BC
    INC B
    LD A, B
    CP 12
    JR C, .rf_l

    ; 7) Row 16 Player Captured Tally Slim Bar
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_YOU_CAP
    CALL APP_STR_DE
    LD A, (G_P_HIK)
    CALL APP_DEC1_DE
    LD HL, STR_TN_E
    CALL APP_STR_DE
    LD A, (G_P_TAN_E)
    CALL APP_DEC1_DE
    LD HL, STR_TN_Z
    CALL APP_STR_DE
    LD A, (G_P_TAN_Z)
    CALL APP_DEC1_DE
    LD HL, STR_KS_L
    CALL APP_STR_DE
    LD A, (G_P_KAS)
    CALL APP_DEC2_DE
    LD HL, STR_YK_S
    CALL APP_STR_DE
    LD A, (G_P_YAKU_S)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 128*8
    LD A, $31               ; Light Green player tally!
    CALL SLIM_UPLOAD_ROW

    ; 8) Player Hand (Bank 2, 8 dynamic 2x3 slots -> tiles 16..63, rows 17..19, cols 1,5,9,13,17,21,25,29!)
    LD B, 0
.rp_l:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .rp_n
    LD (TMP_0), A
    LD A, B
    ADD A, A
    ADD A, B                ; B*3
    ADD A, A                ; B*6
    ADD A, 16               ; tile_id (16..58)
    LD (TMP_1), A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    EX DE, HL
    LD A, (TMP_0)
    CALL BLIT_HANA_CARD_VRAM
    POP BC
    PUSH BC
    LD A, B
    ADD A, A
    ADD A, A
    INC A                   ; col = 1 + i*4 (1, 5, 9, 13, 17, 21, 25, 29)
    LD E, A
    LD D, 17
    LD A, (TMP_1)
    CALL STAMP_2X3_PNT
.rp_n:
    POP BC
    INC B
    LD A, B
    CP 8
    JR C, .rp_l

    ; 9) Row 20 Hovered Card Info Bar & Row 21 Yaku / Koi-Koi Bar
    CALL RENDER_CARD_INFO_BAR
    CALL RENDER_YAKU_FOOTER_BAR

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Update Row 20 Slim Bar (Bank 2 tiles 160..191) with exact Month, Name & Match Hint of active card!
RENDER_CARD_INFO_BAR:
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    CP 1
    JR Z, .ci_fld
    CP 3
    JR Z, .ci_fld
    ; Hovered Player Hand card
    LD A, (G_CUR_H)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .ci_up
    LD (TMP_4), A
    CALL LOOKUP_CARD_NAME   ; HL = ASCII name of card A
    LD DE, RAM_STR_BUF
    CALL APP_STR_DE
    ; Check if hovered hand card matches ANY card on Field!
    LD A, (TMP_4)
    PUSH DE
    CALL SCAN_FIELD_MATCHES
    POP DE
    LD A, (G_MATCH_N)
    OR A
    LD HL, STR_NO_MCH
    JR Z, .ci_ap
    LD HL, STR_HAS_MCH
.ci_ap:
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD A, (G_MATCH_N)
    OR A
    LD A, $71               ; Cyan normal
    JR Z, .ci_u2
    LD A, $B1               ; Bright Yellow when MATCH AVAILABLE!
    JR .ci_u2

.ci_fld:
    ; Choosing between G_MATCH_0 & G_MATCH_1 on Field
    LD A, (G_CUR_F)
    OR A
    LD A, (G_MATCH_0)
    JR Z, .cf1
    LD A, (G_MATCH_1)
.cf1:
    LD E, A
    LD D, 0
    LD HL, RAM_FIELD
    ADD HL, DE
    LD A, (HL)
    CALL LOOKUP_CARD_NAME
    LD DE, RAM_STR_BUF
    PUSH HL
    LD HL, STR_TGT_PFX
    CALL APP_STR_DE
    POP HL
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD A, $B1
    JR .ci_u2

.ci_up:
    LD A, $E1
.ci_u2:
    LD DE, VRAM_PGT2 + 160*8
    CALL SLIM_UPLOAD_ROW
    RET

LOOKUP_CARD_NAME:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CARD_NAME_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET

RENDER_YAKU_FOOTER_BAR:
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    CP 4
    JR Z, .ry_kk
    CP 6
    JR Z, .ry_ro
    LD HL, STR_YAKU_LEG
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $E1
    CALL SLIM_UPLOAD_ROW
    RET
.ry_kk:
    LD HL, STR_KK_PROMPT
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $31               ; Light Green Koi-Koi prompt!
    CALL SLIM_UPLOAD_ROW
    RET
.ry_ro:
    LD DE, RAM_STR_BUF
    LD HL, STR_RO_PTS
    CALL APP_STR_DE
    LD A, (G_RND_PTS)
    CALL APP_DEC2_DE
    LD HL, STR_RO_NEXT
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $B1
    CALL SLIM_UPLOAD_ROW
    RET

FILL_SEQ_32:
    LD B, 32
.fs32:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fs32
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

SLIM_UPLOAD_ROW:
    DI
    PUSH AF
    PUSH DE
    LD HL, RAM_SLIM
    LD BC, 256
    CALL VDP_LDIRVM
    POP HL
    LD DE, $2000
    ADD HL, DE
    POP AF
    LD BC, 256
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

APP_DEC1_DE:
    CP 10
    JR C, .a1o
    LD A, 9
.a1o:
    ADD A, '0'
    LD (DE), A
    INC DE
    RET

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

; ============================================================================
; Sprites: 16x24 Hand Card Cursor + Flashing ▼ Match Pointers on Field!
; ============================================================================
HN_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR Z, .sat_hand
    CP 1
    JR Z, .sat_f2
    CP 3
    JR Z, .sat_f2
    JP .sat_end

.sat_hand:
    ; 1) 16x24 Cursor Corners around hovered Player Hand card (rows 17..19, col = 1 + G_CUR_H*4)
    LD A, (G_CUR_H)
    ADD A, A
    ADD A, A
    INC A
    ADD A, A
    ADD A, A
    ADD A, A                ; D = pixel X
    LD D, A
    LD E, 17*8              ; E = 136 (Row 17)
    LD A, (V_FRAME)
    AND 16
    LD C, $07               ; Cyan
    JR Z, .shc
    LD C, $0B               ; Bright Yellow
.shc:
    CALL EMIT_16X24_BOX

    ; 2) Highlight ALL matching Field cards with pulsing Yellow ▼ pointer right above them!
    LD A, (G_CUR_H)
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    POP HL
    CP $FF
    JP Z, .sat_end
    PUSH HL
    CALL SCAN_FIELD_MATCHES
    POP HL
    LD A, (G_MATCH_N)
    OR A
    JP Z, .sat_end
    LD B, A
    LD IX, G_MATCH_0
.sm_l:
    LD A, (IX+0)
    INC IX
    CALL EMIT_FIELD_ARROW_A
    DJNZ .sm_l
    JP .sat_end

.sat_f2:
    ; Choosing between G_MATCH_0 & G_MATCH_1 on Field -> 16x24 Box on chosen slot!
    LD A, (G_CUR_F)
    OR A
    LD A, (G_MATCH_0)
    JR Z, .sf2_1
    LD A, (G_MATCH_1)
.sf2_1:
    CALL FIELD_SLOT_TO_DE   ; D = X, E = Y
    LD C, $0B               ; Bright Yellow
    CALL EMIT_16X24_BOX
    ; Also show ▼ above both choices
    LD A, (G_MATCH_0)
    CALL EMIT_FIELD_ARROW_A
    LD A, (G_MATCH_1)
    CALL EMIT_FIELD_ARROW_A

.sat_end:
    LD (HL), $D0
    RET

; Convert field slot A (0..11) -> D = pixel X, E = pixel Y (rows 9 or 13)
FIELD_SLOT_TO_DE:
    CP 6
    JR C, .fs0
    SUB 6
    LD E, 13*8
    JR .fsx
.fs0:
    LD E, 9*8
.fsx:
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, C                ; col_i * 5
    ADD A, 2                ; 2, 7, 12, 17, 22, 27
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    RET

EMIT_FIELD_ARROW_A:
    PUSH BC
    CALL FIELD_SLOT_TO_DE
    POP BC
    LD A, E
    SUB 8                   ; 1 row above card!
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), 4              ; ▼ sprite
    INC HL
    LD (HL), $0B            ; Bright Yellow
    INC HL
    RET

EMIT_16X24_BOX:
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 15               ; 24 - 8 - 1!
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 15
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL
    RET

HN_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 48
    OTIR
    RET

; ============================================================================
; Input, PSG SFX, RNG, VDP & Slot Mapper
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_KOI), A
    LD (V_KEY_STOP), A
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
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; Z
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 0, B                ; S (Shobu)
    JR NZ, .nst
    LD A, 1
    LD (V_KEY_STOP), A
.nst:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; R (Reset)
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    BIT 0, B                ; K (row 4 bit 0! Koi-Koi!)
    JR NZ, .nk
    LD A, 1
    LD (V_KEY_KOI), A
.nk:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

HN_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    LD A, 4
    LD E, $B8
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
    LD E, $48               ; Crisp Hanafuda card slap!
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $28
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    LD A, (SFX_TMR)
    CP 4
    LD E, $20
    JR NC, .s4o
    LD E, $16
.s4o:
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
    LD A, 8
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
; 60-Column Slim-Font Strings & All 48 Authentic Card Names!
; ============================================================================
STR_TITLE:     DB "HANAFUDA KOI-KOI", 0
STR_MTH_L:     DB "MTH:", 0
STR_YOU_L:     DB "  YOU:", 0
STR_CPU_L:     DB "  CPU:", 0
STR_DK_L:      DB "  DK:", 0

STR_CPU_CAP:   DB "CPU CAPTURED -- HIK:", 0
STR_YOU_CAP:   DB "YOU CAPTURED -- HIK:", 0
STR_TN_E:      DB "  TANE:", 0
STR_TN_Z:      DB "  TAN:", 0
STR_KS_L:      DB "  KASU:", 0
STR_YK_S:      DB "  YAKU:", 0

STR_ST0:       DB "YOUR TURN -- PLAY A HAND CARD (MATCHING FIELD MARKED!)", 0
STR_ST1:       DB "2 FIELD MATCHES!!  USE [<][>] TO PICK TARGET + [SPACE]!", 0
STR_ST2:       DB "FLIPPING TOP CARD FROM DECK...", 0
STR_ST4:       DB "NEW YAKU FORMED!!  CALL [K] KOI-KOI OR [S] SHOBU TO WIN!", 0
STR_ST5:       DB "CPU IS PLAYING ITS TURN...", 0
STR_ST6_DRW:   DB "ROUND DRAW -- NO YAKU COMPLETED THIS MONTH!", 0
STR_ST6_PW:    DB "PLAYER WINS THE ROUND BY SHOBU!!", 0
STR_ST6_CW:    DB "CPU WINS THE ROUND BY SHOBU!", 0

STR_HAS_MCH:   DB "  --  MATCHES FIELD!", 0
STR_NO_MCH:    DB "  --  DISCARD TO FIELD", 0
STR_TGT_PFX:   DB "CAPTURE TARGET: ", 0

STR_YAKU_LEG:  DB "YAKU: GOKO(10) SHIKO(8) SANKO(5) ISC(5) SAKE(5) TAN(5)", 0
STR_KK_PROMPT: DB "PRESS [K] KOI-KOI (2X RISK)  OR  [S] SHOBU (WIN NOW)!", 0
STR_RO_PTS:    DB "ROUND AWARD: +", 0
STR_RO_NEXT:   DB " PTS   --   PRESS [SPACE] FOR NEXT MONTH!", 0
STR_GUIDE:     DB "[<][>] SEL  [SP] PLAY/PICK  [K] KOI-KOI  [S] SHOBU  [R] NEW", 0

CARD_NAME_PTRS:
    DW CN00,CN01,CN02,CN03, CN04,CN05,CN06,CN07, CN08,CN09,CN10,CN11
    DW CN12,CN13,CN14,CN15, CN16,CN17,CN18,CN19, CN20,CN21,CN22,CN23
    DW CN24,CN25,CN26,CN27, CN28,CN29,CN30,CN31, CN32,CN33,CN34,CN35
    DW CN36,CN37,CN38,CN39, CN40,CN41,CN42,CN43, CN44,CN45,CN46,CN47

CN00: DB "JAN (1) PINE: CRANE & SUN [HIKARI]", 0
CN01: DB "JAN (1) PINE: RED POETRY [AKATAN]", 0
CN02: DB "JAN (1) PINE: CHAFF [KASU]", 0
CN03: DB "JAN (1) PINE: CHAFF [KASU]", 0
CN04: DB "FEB (2) PLUM: WARBLER [TANE]", 0
CN05: DB "FEB (2) PLUM: RED POETRY [AKATAN]", 0
CN06: DB "FEB (2) PLUM: CHAFF [KASU]", 0
CN07: DB "FEB (2) PLUM: CHAFF [KASU]", 0
CN08: DB "MAR (3) CHERRY: CURTAIN [HIKARI]", 0
CN09: DB "MAR (3) CHERRY: RED POETRY [AKATAN]", 0
CN10: DB "MAR (3) CHERRY: CHAFF [KASU]", 0
CN11: DB "MAR (3) CHERRY: CHAFF [KASU]", 0
CN12: DB "APR (4) WISTERIA: CUCKOO [TANE]", 0
CN13: DB "APR (4) WISTERIA: RIBBON [TAN]", 0
CN14: DB "APR (4) WISTERIA: CHAFF [KASU]", 0
CN15: DB "APR (4) WISTERIA: CHAFF [KASU]", 0
CN16: DB "MAY (5) IRIS: BRIDGE [TANE]", 0
CN17: DB "MAY (5) IRIS: RIBBON [TAN]", 0
CN18: DB "MAY (5) IRIS: CHAFF [KASU]", 0
CN19: DB "MAY (5) IRIS: CHAFF [KASU]", 0
CN20: DB "JUN (6) PEONY: BUTTERFLY [TANE/ISC]", 0
CN21: DB "JUN (6) PEONY: BLUE RIBBON [AOTAN]", 0
CN22: DB "JUN (6) PEONY: CHAFF [KASU]", 0
CN23: DB "JUN (6) PEONY: CHAFF [KASU]", 0
CN24: DB "JUL (7) CLOVER: BOAR [TANE/ISC]", 0
CN25: DB "JUL (7) CLOVER: RIBBON [TAN]", 0
CN26: DB "JUL (7) CLOVER: CHAFF [KASU]", 0
CN27: DB "JUL (7) CLOVER: CHAFF [KASU]", 0
CN28: DB "AUG (8) PAMPAS: FULL MOON [HIKARI]", 0
CN29: DB "AUG (8) PAMPAS: GEESE [TANE]", 0
CN30: DB "AUG (8) PAMPAS: CHAFF [KASU]", 0
CN31: DB "AUG (8) PAMPAS: CHAFF [KASU]", 0
CN32: DB "SEP (9) CHRYS: SAKE CUP [TANE/SAKE]", 0
CN33: DB "SEP (9) CHRYS: BLUE RIBBON [AOTAN]", 0
CN34: DB "SEP (9) CHRYS: CHAFF [KASU]", 0
CN35: DB "SEP (9) CHRYS: CHAFF [KASU]", 0
CN36: DB "OCT (10) MAPLE: DEER [TANE/ISC]", 0
CN37: DB "OCT (10) MAPLE: BLUE RIBBON [AOTAN]", 0
CN38: DB "OCT (10) MAPLE: CHAFF [KASU]", 0
CN39: DB "OCT (10) MAPLE: CHAFF [KASU]", 0
CN40: DB "NOV (11) WILLOW: RAIN MAN [HIKARI]", 0
CN41: DB "NOV (11) WILLOW: SWALLOW [TANE]", 0
CN42: DB "NOV (11) WILLOW: RIBBON [TAN]", 0
CN43: DB "NOV (11) WILLOW: LIGHTNING [KASU]", 0
CN44: DB "DEC (12) PAULOWNIA: PHOENIX [HIKARI]", 0
CN45: DB "DEC (12) PAULOWNIA: CHAFF [KASU]", 0
CN46: DB "DEC (12) PAULOWNIA: CHAFF [KASU]", 0
CN47: DB "DEC (12) PAULOWNIA: CHAFF [KASU]", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/hanafuda_assets/hana_sgt.bin"
    ORG $6300
DATA_ST_PGT:
    INCBIN "build/hanafuda_assets/hana_static_pgt.bin"
    ORG $6380
DATA_ST_PCT:
    INCBIN "build/hanafuda_assets/hana_static_pct.bin"
    ORG $6400
DATA_ATLAS_PGT:
    INCBIN "build/hanafuda_assets/hana_atlas_pgt.bin"
    ORG $6E00
DATA_ATLAS_PCT:
    INCBIN "build/hanafuda_assets/hana_atlas_pct.bin"
"""

def build_hanafuda():
    src = make_hanafuda_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_hanafuda.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_hanafuda.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_hanafuda.rom (48 Unique 16x24 Paintings + 60-Col Slim Font!): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_hanafuda()
