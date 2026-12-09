; ============================================================================
; NOVA: DEEP CAVE (PoC) - Deckbuilder Engine (Shuffle, Draw, Hand, 16 Cards)
; ============================================================================

; Initialize 8-card starter deck: 3x STRIKE, 3x GUARD, 1x SPARK, 1x TORCH OIL
DECK_INIT_STARTER:
        LD HL, DECK_MASTER
        LD (HL), CARD_STRIKE
        INC HL
        LD (HL), CARD_STRIKE
        INC HL
        LD (HL), CARD_STRIKE
        INC HL
        LD (HL), CARD_GUARD
        INC HL
        LD (HL), CARD_GUARD
        INC HL
        LD (HL), CARD_GUARD
        INC HL
        LD (HL), CARD_SPARK
        INC HL
        LD (HL), CARD_TORCH_OIL
        LD A, 8
        LD (DECK_COUNT), A
        RET

; Reset piles for a new floor: clear EXHAUST bits, fill DRAW_PILE, shuffle
DECK_START_FLOOR:
        LD A, (DECK_COUNT)
        LD B, A
        LD HL, DECK_MASTER
        LD DE, DRAW_PILE
        LD C, 0
.DSF_LP:
        LD A, (HL)
        AND 0x7F ; clear EXHAUST bit 7
        LD (HL), A
        INC HL
        LD A, C
        LD (DE), A
        INC DE
        INC C
        DJNZ .DSF_LP

        LD A, (DECK_COUNT)
        LD (DRAW_COUNT), A
        XOR A
        LD (DISCARD_COUNT), A
        LD A, CARD_EMPTY
        LD (HAND_SLOTS), A
        LD (HAND_SLOTS + 1), A
        LD (HAND_SLOTS + 2), A
        CALL DECK_SHUFFLE_DRAW
        RET

; Fisher-Yates shuffle of DRAW_PILE[0..DRAW_COUNT-1]
DECK_SHUFFLE_DRAW:
        LD A, (DRAW_COUNT)
        CP 2
        RET C
        DEC A
        LD B, A ; i = count-1 down to 1
.SH_LP:
        PUSH BC
        CALL RNG_NEXT
        ; j = A mod (B + 1)
        LD C, B
        INC C
.SH_MOD:
        CP C
        JR C, .SH_MOK
        SUB C
        JR .SH_MOD
.SH_MOK:
        ; swap DRAW_PILE[B] and DRAW_PILE[A]
        LD E, A
        LD D, 0
        LD HL, DRAW_PILE
        ADD HL, DE
        LD C, (HL) ; C = DRAW_PILE[j]
        PUSH HL
        LD E, B
        LD D, 0
        LD HL, DRAW_PILE
        ADD HL, DE
        LD A, (HL) ; A = DRAW_PILE[i]
        LD (HL), C
        POP HL
        LD (HL), A
        POP BC
        DJNZ .SH_LP
        RET

; Move DISCARD_PILE -> DRAW_PILE and shuffle
DECK_RESHUFFLE_DISCARD:
        LD A, (DISCARD_COUNT)
        OR A
        RET Z
        LD C, A
        LD B, 0
        LD HL, DISCARD_PILE
        LD DE, DRAW_PILE
        LDIR
        LD A, (DISCARD_COUNT)
        LD (DRAW_COUNT), A
        XOR A
        LD (DISCARD_COUNT), A
        CALL DECK_SHUFFLE_DRAW
        RET

; Draw 1 card index from DRAW_PILE -> A (or CARD_EMPTY if none available)
DECK_DRAW_ONE:
        LD A, (DRAW_COUNT)
        OR A
        JR NZ, .DDO_POP
        CALL DECK_RESHUFFLE_DISCARD
        LD A, (DRAW_COUNT)
        OR A
        JR NZ, .DDO_POP
        LD A, CARD_EMPTY
        RET
.DDO_POP:
        DEC A
        LD (DRAW_COUNT), A
        LD E, A
        LD D, 0
        LD HL, DRAW_PILE
        ADD HL, DE
        LD A, (HL)
        RET

; Push card index A onto DISCARD_PILE
DECK_PUSH_DISCARD:
        CP CARD_EMPTY
        RET Z
        LD C, A
        LD A, (DISCARD_COUNT)
        CP 32
        RET NC
        LD E, A
        LD D, 0
        LD HL, DISCARD_PILE
        ADD HL, DE
        LD (HL), C
        INC A
        LD (DISCARD_COUNT), A
        RET

; Draw 1 card directly into the first empty HAND_SLOTS[0..2]
DECK_DRAW_TO_EMPTY_SLOT:
        LD HL, HAND_SLOTS
        LD B, 3
.DTS_LP:
        LD A, (HL)
        CP CARD_EMPTY
        JR Z, .DTS_PUT
        INC HL
        DJNZ .DTS_LP
        RET ; hand full (3 cards)
.DTS_PUT:
        PUSH HL
        CALL DECK_DRAW_ONE
        POP HL
        LD (HL), A
        RET

; Turn Start: DEF reset/carry, MP refill + FOCUS, discard remaining hand, draw 3
DECK_TURN_START:
        ; 1. DEF reset or BROKEN SHIELD half-carry
        LD A, (P_RELICS)
        AND RLC_BRK_SHLD
        JR Z, .DTS_DEF0
        LD A, (P_DEF)
        SRL A
        LD (P_DEF), A
        JR .DTS_MP
.DTS_DEF0:
        XOR A
        LD (P_DEF), A

.DTS_MP:
        ; 2. MP refill + FOCUS bonus (capped at 9)
        LD A, (P_MAX_MP)
        LD B, A
        LD A, (P_FOCUS_NEXT)
        ADD A, B
        CP 10
        JR C, .DTS_MPOK
        LD A, 9
.DTS_MPOK:
        LD (P_MP), A
        XOR A
        LD (P_FOCUS_NEXT), A
        LD (P_CARDS_TURN), A
        LD (P_SPIKE_DMG), A
        LD (P_DARK_MULT), A
        LD (P_BLUE_MOD), A

        ; 3. Discard remaining hand slots
        LD HL, HAND_SLOTS
        LD B, 3
.DTS_DISC:
        PUSH BC
        PUSH HL
        LD A, (HL)
        LD (HL), CARD_EMPTY
        CALL DECK_PUSH_DISCARD
        POP HL
        INC HL
        POP BC
        DJNZ .DTS_DISC

        ; 4. Draw 3 new cards into HAND_SLOTS[0..2]
        CALL DECK_DRAW_ONE
        LD (HAND_SLOTS), A
        CALL DECK_DRAW_ONE
        LD (HAND_SLOTS + 1), A
        CALL DECK_DRAW_ONE
        LD (HAND_SLOTS + 2), A
        RET

; Add card byte A to DECK_MASTER (if < 32)
DECK_ADD_CARD:
        LD C, A
        LD A, (DECK_COUNT)
        CP 32
        RET NC
        LD E, A
        LD D, 0
        LD HL, DECK_MASTER
        ADD HL, DE
        LD (HL), C
        INC A
        LD (DECK_COUNT), A
        RET

; Purge card at DECK_MASTER index A, shift down, and rebuild floor piles safely
DECK_PURGE_INDEX:
        LD C, A
        LD A, (DECK_COUNT)
        CP 4
        RET C ; safety minimum 3 cards
        DEC A
        LD (DECK_COUNT), A
        ; Shift DECK_MASTER[C+1 .. old_count-1] down by 1
        SUB C
        JR Z, .DPI_REBUILD
        LD B, A
        LD E, C
        LD D, 0
        LD HL, DECK_MASTER
        ADD HL, DE
        LD D, H
        LD E, L
        INC HL
.DPI_SH:
        LD A, (HL)
        LD (DE), A
        INC HL
        INC DE
        DJNZ .DPI_SH
.DPI_REBUILD:
        CALL DECK_START_FLOOR
        ; Re-draw 3 cards into hand without resetting MP/DEF
        CALL DECK_DRAW_ONE
        LD (HAND_SLOTS), A
        CALL DECK_DRAW_ONE
        LD (HAND_SLOTS + 1), A
        CALL DECK_DRAW_ONE
        LD (HAND_SLOTS + 2), A
        RET

; Helper: HL = &CARD_TABLE[card_id * 8] (preserves BC, DE)
GET_CARD_ROW:
        PUSH DE
        AND 0x3F
        LD L, A
        LD H, 0
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, CARD_TABLE
        ADD HL, DE
        POP DE
        RET

; Helper: Given card_byte A -> returns B=mp_cost, C=flags, D=val, E=aux
GET_CARD_STATS:
        PUSH IX
        LD C, A
        AND 0x3F
        CALL GET_CARD_ROW
        PUSH HL
        POP IX
        BIT 6, C ; upgraded?
        JR NZ, .GCS_UPG
        LD B, (IX+0) ; base_mp
        LD C, (IX+2) ; flags
        LD D, (IX+3) ; base_val
        LD E, (IX+5) ; aux_base
        POP IX
        RET
.GCS_UPG:
        LD B, (IX+1) ; upg_mp
        LD C, (IX+2) ; flags
        LD D, (IX+4) ; upg_val
        LD E, (IX+6) ; aux_upg
        POP IX
        RET

; ============================================================================
; PLAY_HAND_SLOT: Play card in HAND_SLOTS[A] (A = 0, 1, or 2)
; Free action (does NOT end turn!).
; ============================================================================
PLAY_HAND_SLOT:
        LD (TEMP_A), A ; slot 0..2
        LD E, A
        LD D, 0
        LD HL, HAND_SLOTS
        ADD HL, DE
        LD A, (HL)
        CP CARD_EMPTY
        RET Z ; empty slot

        LD (TEMP_B), A ; deck_idx
        LD E, A
        LD D, 0
        LD HL, DECK_MASTER
        ADD HL, DE
        LD A, (HL)
        LD (TEMP_C), A ; card_byte (id + bit6 upg)

        ; Exit detail view if active
        XOR A
        LD (DETAIL_MODE), A

        ; Load stats: B=mp_cost, C=flags, D=val, E=aux
        LD A, (TEMP_C)
        CALL GET_CARD_STATS
        LD (GEN_SCRATCH+0), BC ; +0=flags(C), +1=mp_cost(B)
        LD (GEN_SCRATCH+2), DE ; +2=aux(E), +3=val(D)

        ; Check MP >= cost
        LD A, (P_MP)
        CP B
        JR NC, .PHS_MPOK
        LD HL, STR_LOG_NO_MP
        CALL LOG_PUSH
        RET
.PHS_MPOK:
        ; Check card-specific preconditions BEFORE spending MP
        LD A, (TEMP_C)
        AND 0x3F
        CP CARD_MANA_TAP
        JR NZ, .PHS_CHK_FLR
        ; MANA TAP requires P_HP > aux
        LD A, (P_HP)
        LD B, E
        CP B
        JR Z, .PHS_LOWHP
        JR NC, .PHS_CHK_TGT
.PHS_LOWHP:
        LD HL, STR_LOG_LOW_HP
        CALL LOG_PUSH
        RET

.PHS_CHK_FLR:
        CP CARD_FLARE
        JR NZ, .PHS_CHK_DP
        ; FLARE requires P_TORCH >= aux
        LD A, (P_TORCH)
        CP E
        JR NC, .PHS_CHK_TGT
        LD HL, STR_LOG_NO_TORCH
        CALL LOG_PUSH
        RET

.PHS_CHK_DP:
        CP CARD_DARK_PACT
        JR NZ, .PHS_CHK_TGT
        ; DARK PACT requires P_TORCH <= val (10 or 15)
        LD A, D
        LD B, A
        LD A, (P_TORCH)
        CP B
        JR Z, .PHS_CHK_TGT
        JR C, .PHS_CHK_TGT
        LD HL, STR_LOG_DARK_FAIL
        CALL LOG_PUSH
        RET

.PHS_CHK_TGT:
        ; Target checks based on flags C
        LD A, (GEN_SCRATCH+0) ; flags
        BIT 1, A ; needs ADJ enemy?
        JR Z, .PHS_T_VIS
        CALL FIND_ADJ_ENEMY
        JR C, .PHS_COMMIT
        LD HL, STR_LOG_NO_ADJ
        CALL LOG_PUSH
        RET
.PHS_T_VIS:
        BIT 2, A ; needs VIS enemy?
        JR Z, .PHS_T_ALL
        CALL FIND_VIS_ENEMY
        JR C, .PHS_COMMIT
        LD HL, STR_LOG_NO_VIS
        CALL LOG_PUSH
        RET
.PHS_T_ALL:
        BIT 3, A ; needs >=1 VIS enemy?
        JR Z, .PHS_COMMIT
        CALL FIND_VIS_ENEMY
        JR C, .PHS_COMMIT
        LD HL, STR_LOG_NO_VIS
        CALL LOG_PUSH
        RET

.PHS_COMMIT:
        ; IX holds target enemy (if ADJ or VIS). Save IX!
        PUSH IX

        ; Deduct MP
        LD A, (GEN_SCRATCH+1) ; mp_cost
        LD B, A
        LD A, (P_MP)
        SUB B
        LD (P_MP), A

        ; Remove card from HAND_SLOTS[slot] IMMEDIATELY (so draw cards can refill it!)
        LD A, (TEMP_A)
        LD E, A
        LD D, 0
        LD HL, HAND_SLOTS
        ADD HL, DE
        LD (HL), CARD_EMPTY

        ; Exhaust or Discard
        LD A, (GEN_SCRATCH+0) ; flags
        BIT 0, A
        JR Z, .PHS_TODISC
        ; Set EXHAUST bit7 on DECK_MASTER[deck_idx]
        LD A, (TEMP_B)
        LD E, A
        LD D, 0
        LD HL, DECK_MASTER
        ADD HL, DE
        SET 7, (HL)
        JR .PHS_COUNTERS
.PHS_TODISC:
        LD A, (TEMP_B)
        CALL DECK_PUSH_DISCARD

.PHS_COUNTERS:
        ; Increment P_CARDS_TURN (cap 30) and P_CARDS_TOTAL
        LD A, (P_CARDS_TURN)
        CP 30
        JR NC, .PHS_CT_CAP
        INC A
        LD (P_CARDS_TURN), A
.PHS_CT_CAP:
        LD HL, (P_CARDS_TOTAL)
        INC HL
        LD (P_CARDS_TOTAL), HL

        ; Check BLUE CRYSTAL relic (every 3 cards played -> MP+1)
        LD A, (P_RELICS)
        AND RLC_BLUE_CRYS
        JR Z, .PHS_EXEC
        LD A, (P_BLUE_MOD)
        INC A
        CP 3
        JR C, .PHS_BM_SV
        XOR A
        LD (P_BLUE_MOD), A
        LD A, (P_MP)
        CP 9
        JR NC, .PHS_EXEC
        INC A
        LD (P_MP), A
        LD HL, STR_LOG_BLUE_C
        CALL LOG_PUSH
        JR .PHS_EXEC
.PHS_BM_SV:
        LD (P_BLUE_MOD), A

.PHS_EXEC:
        POP IX ; restore target enemy IX
        LD A, (GEN_SCRATCH+3)
        LD D, A ; D = val
        LD A, (GEN_SCRATCH+2)
        LD E, A ; E = aux
        LD A, (TEMP_C)
        AND 0x3F

        CP CARD_STRIKE
        JP Z, .EF_STRIKE
        CP CARD_GUARD
        JP Z, .EF_GUARD
        CP CARD_SPARK
        JP Z, .EF_SPARK
        CP CARD_TORCH_OIL
        JP Z, .EF_TORCH_OIL
        CP CARD_QUICK_DRAW
        JP Z, .EF_QUICK_DRAW
        CP CARD_MANA_TAP
        JP Z, .EF_MANA_TAP
        CP CARD_CHAIN_SPK
        JP Z, .EF_CHAIN_SPK
        CP CARD_OVERLOAD
        JP Z, .EF_OVERLOAD
        CP CARD_IRON_WALL
        JP Z, .EF_GUARD ; same DEF gain handler!
        CP CARD_FORTIFY
        JP Z, .EF_FORTIFY
        CP CARD_SHLD_BASH
        JP Z, .EF_SHLD_BASH
        CP CARD_SPIKE_GRD
        JP Z, .EF_SPIKE_GRD
        CP CARD_FLARE
        JP Z, .EF_FLARE
        CP CARD_DARK_PACT
        JP Z, .EF_DARK_PACT
        CP CARD_DRAIN
        JP Z, .EF_DRAIN
        CP CARD_FOCUS
        JP Z, .EF_FOCUS
        JP .PHS_FINISH

.EF_STRIKE:
        LD A, (P_ATK)
        ADD A, D
        CALL DEAL_CARD_DMG_TO_IX
        JP .PHS_FINISH

.EF_GUARD:
        LD A, (P_DEF)
        ADD A, D
        CP 99
        JR C, .EFG_OK
        LD A, 99
.EFG_OK:
        LD (P_DEF), A
        LD A, D
        LD (FMT_NUM), A
        LD HL, STR_EF_DEF
        CALL LOG_PUSH_FMT
        JP .PHS_FINISH

.EF_SPARK:
        LD A, D
        CALL DEAL_CARD_DMG_TO_IX
        JP .PHS_FINISH

.EF_TORCH_OIL:
        LD A, (P_TORCH)
        ADD A, D
        LD B, A
        LD A, (P_MAX_TORCH)
        CP B
        JR NC, .EFT_OK
        LD B, A
.EFT_OK:
        LD A, B
        LD (P_TORCH), A
        LD A, D
        LD (FMT_NUM), A
        LD HL, STR_EF_TORCH
        CALL LOG_PUSH_FMT
        JP .PHS_FINISH

.EF_QUICK_DRAW:
        ; If upgraded (aux E == 1), +1 MP
        LD A, E
        OR A
        JR Z, .EFQ_DR
        LD A, (P_MP)
        CP 9
        JR NC, .EFQ_DR
        INC A
        LD (P_MP), A
.EFQ_DR:
        CALL DECK_DRAW_TO_EMPTY_SLOT
        LD HL, STR_EF_QDRAW
        CALL LOG_PUSH
        JP .PHS_FINISH

.EF_MANA_TAP:
        ; HP -= aux (E), MP += val (D), Draw 1
        LD A, (P_HP)
        SUB E
        LD (P_HP), A
        LD A, (P_MP)
        ADD A, D
        CP 9
        JR C, .EFM_OK
        LD A, 9
.EFM_OK:
        LD (P_MP), A
        CALL DECK_DRAW_TO_EMPTY_SLOT
        LD HL, STR_EF_MTAP
        CALL LOG_PUSH
        JP .PHS_FINISH

.EF_CHAIN_SPK:
        ; dmg = P_CARDS_TURN * val (2 or 3)
        LD A, (P_CARDS_TURN)
        LD B, D
        LD C, A
        XOR A
.EFC_MUL:
        ADD A, C
        CP 99
        JR C, .EFC_MC
        LD A, 99
.EFC_MC:
        DJNZ .EFC_MUL
        CALL DEAL_CARD_DMG_TO_IX
        JP .PHS_FINISH

.EF_OVERLOAD:
        LD A, D
        CALL DEAL_CARD_DMG_TO_IX
        JP .PHS_FINISH

.EF_FORTIFY:
        LD A, (P_DEF)
        ADD A, A
        CP 99
        JR C, .EFF_OK
        LD A, 99
.EFF_OK:
        LD (P_DEF), A
        LD (FMT_NUM), A
        LD HL, STR_EF_FORT
        CALL LOG_PUSH_FMT
        JP .PHS_FINISH

.EF_SHLD_BASH:
        LD A, (P_DEF)
        OR A
        JR NZ, .EFSB_GO
        LD A, 1 ; minimum 1 dmg even if DEF=0
.EFSB_GO:
        CALL DEAL_CARD_DMG_TO_IX
        JP .PHS_FINISH

.EF_SPIKE_GRD:
        LD A, (P_DEF)
        ADD A, D
        CP 99
        JR C, .EFSG_D
        LD A, 99
.EFSG_D:
        LD (P_DEF), A
        LD A, (P_SPIKE_DMG)
        ADD A, E
        LD (P_SPIKE_DMG), A
        LD A, D
        LD (FMT_NUM), A
        LD HL, STR_EF_SPIKE
        CALL LOG_PUSH_FMT
        JP .PHS_FINISH

.EF_FLARE:
        ; TORCH -= aux (E), deal val (D) to ALL visible enemies!
        LD A, (P_TORCH)
        SUB E
        LD (P_TORCH), A
        LD (TEMP_D), A
        ; Loop all enemies
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.EFL_LP:
        PUSH BC
        PUSH DE
        LD A, (IX+0)
        OR A
        JR Z, .EFL_NX
        PUSH DE
        LD D, (IX+2)
        LD A, (IX+3)
        CALL GET_VIS_PTR
        POP DE
        LD A, (HL)
        CP 0xFF
        JR NZ, .EFL_NX
        LD A, D
        CALL DEAL_CARD_DMG_TO_IX
.EFL_NX:
        POP DE
        POP BC
        LD HL, 16
        PUSH DE
        EX DE, HL
        ADD IX, DE
        POP DE
        DJNZ .EFL_LP
        JP .PHS_FINISH

.EF_DARK_PACT:
        LD A, 1
        LD (P_DARK_MULT), A
        LD HL, STR_LOG_DARK_OK
        CALL LOG_PUSH
        JP .PHS_FINISH

.EF_DRAIN:
        PUSH DE
        LD A, D
        CALL DEAL_CARD_DMG_TO_IX
        POP DE
        LD A, (P_HP)
        ADD A, E
        LD B, A
        LD A, (P_MAX_HP)
        CP B
        JR NC, .EFD_OK
        LD B, A
.EFD_OK:
        LD A, B
        LD (P_HP), A
        LD A, E
        LD (FMT_NUM), A
        LD HL, STR_EF_DRAIN
        CALL LOG_PUSH_FMT
        JP .PHS_FINISH

.EF_FOCUS:
        LD A, (P_FOCUS_NEXT)
        ADD A, D
        LD (P_FOCUS_NEXT), A
        LD HL, STR_EF_FOCUS
        CALL LOG_PUSH
        JP .PHS_FINISH

.PHS_FINISH:
        ; Check if B10F Boss died during card play
        LD A, (GAME_STATE)
        CP ST_PLAY
        RET NZ
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_INTENT_BAR
        RET

STR_EF_DEF:     DB "GAINED +# DEF!", 0
STR_EF_TORCH:   DB "TORCH OIL: +# TORCH (EXHAUSTED).", 0
STR_EF_QDRAW:   DB "QUICK DRAW! DREW 1 CARD.", 0
STR_EF_MTAP:    DB "MANA TAP! +2 MP & DREW 1 CARD.", 0
STR_EF_FORT:    DB "FORTIFY! DEF DOUBLED TO #!", 0
STR_EF_SPIKE:   DB "SPIKE GUARD: +# DEF & COUNTER READY!", 0
STR_EF_DRAIN:   DB "DRAINED +# HP!", 0
STR_EF_FOCUS:   DB "FOCUS: +2 MP NEXT TURN!", 0
