; ============================================================================
; NOVA: DEEP CAVE (PoC) - Master Data Tables, Card/Relic Strings & Assets
; ============================================================================

; ----------------------------------------------------------------------------
; CARD_TABLE: 16 cards x 8 bytes
;   +0: base_mp, +1: upg_mp, +2: flags (b0=EXHAUST, b1=ADJ, b2=VIS, b3=ALL_VIS)
;   +3: base_val, +4: upg_val, +5: aux_base, +6: aux_upg, +7: archetype(0..3)
; ----------------------------------------------------------------------------
CARD_TABLE:
        ; 0: STRIKE (1MP / ADJ ATK+2 -> +: ATK+5)
        DB 1, 1, 0x02,  2,  5,  0,  0, 0
        ; 1: GUARD (1MP / DEF+4 -> +: DEF+7)
        DB 1, 1, 0x00,  4,  7,  0,  0, 0
        ; 2: SPARK (1MP / VIS 3 dmg -> +: 6 dmg)
        DB 1, 1, 0x04,  3,  6,  0,  0, 0
        ; 3: TORCH OIL (0MP / TORCH+8 EXHAUST -> +: TORCH+14 EXHAUST)
        DB 0, 0, 0x01,  8, 14,  0,  0, 0
        ; 4: QUICK DRAW (0MP / Draw 1 -> +: Draw 1 + MP+1)
        DB 0, 0, 0x00,  1,  1,  0,  1, 1
        ; 5: MANA TAP (0MP / HP-2, MP+2, Draw 1 -> +: HP-1, MP+2, Draw 1)
        DB 0, 0, 0x00,  2,  2,  2,  1, 1
        ; 6: CHAIN SPARK (1MP / VIS cards_played*2 -> +: *3)
        DB 1, 1, 0x04,  2,  3,  0,  0, 1
        ; 7: OVERLOAD (2MP / VIS 10 dmg -> +: 15 dmg)
        DB 2, 2, 0x04, 10, 15,  0,  0, 1
        ; 8: IRON WALL (2MP / DEF+10 -> +: DEF+14)
        DB 2, 2, 0x00, 10, 14,  0,  0, 2
        ; 9: FORTIFY (1MP / DEF x2 -> +: 0MP DEF x2)
        DB 1, 0, 0x00,  2,  2,  0,  0, 2
        ; 10: SHIELD BASH (1MP / ADJ dmg=DEF -> +: 0MP dmg=DEF)
        DB 1, 0, 0x02,  1,  1,  0,  0, 2
        ; 11: SPIKE GUARD (1MP / DEF+5, Spike 3 -> +: DEF+8, Spike 5)
        DB 1, 1, 0x00,  5,  8,  3,  5, 2
        ; 12: FLARE (1MP / TORCH-5 ALL VIS 12 -> +: TORCH-4 ALL 16)
        DB 1, 1, 0x08, 12, 16,  5,  4, 3
        ; 13: DARK PACT (0MP / TORCH<=10 x2 DMG -> +: TORCH<=15 x2 DMG)
        DB 0, 0, 0x00, 10, 15,  0,  0, 3
        ; 14: DRAIN (1MP / ADJ 4 dmg + HP+2 -> +: 6 dmg + HP+3)
        DB 1, 1, 0x02,  4,  6,  2,  3, 3
        ; 15: FOCUS (1MP / Next turn MP+2 -> +: 0MP Next turn MP+2)
        DB 1, 0, 0x00,  2,  2,  0,  0, 3

; Card Name Pointer Table (max 11 chars so "[Z] NAME+    1" fits 18 narrow chars!)
CARD_NAME_PTRS:
        DW CN_00, CN_01, CN_02, CN_03
        DW CN_04, CN_05, CN_06, CN_07
        DW CN_08, CN_09, CN_10, CN_11
        DW CN_12, CN_13, CN_14, CN_15

CN_00:  DB "STRIKE", 0
CN_01:  DB "GUARD", 0
CN_02:  DB "SPARK", 0
CN_03:  DB "TORCH OIL", 0
CN_04:  DB "QUICK DRAW", 0
CN_05:  DB "MANA TAP", 0
CN_06:  DB "CHAIN SPARK", 0
CN_07:  DB "OVERLOAD", 0
CN_08:  DB "IRON WALL", 0
CN_09:  DB "FORTIFY", 0
CN_10:  DB "SHIELD BASH", 0
CN_11:  DB "SPIKE GUARD", 0
CN_12:  DB "FLARE", 0
CN_13:  DB "DARK PACT", 0
CN_14:  DB "DRAIN", 0
CN_15:  DB "FOCUS", 0

; Card Short Descriptions (Base) for V Detail View & Reward Screen (max 36 chars)
CARD_DESC_BASE:
        DW CD_00, CD_01, CD_02, CD_03
        DW CD_04, CD_05, CD_06, CD_07
        DW CD_08, CD_09, CD_10, CD_11
        DW CD_12, CD_13, CD_14, CD_15

CD_00:  DB "ADJ ATK+2 (5) DMG", 0
CD_01:  DB "GAIN +4 DEF THIS TURN", 0
CD_02:  DB "SIGHT ENEMY 3 DMG", 0
CD_03:  DB "TORCH +8 (EXHAUST)", 0
CD_04:  DB "DRAW 1 CARD", 0
CD_05:  DB "HP-2, MP+2, DRAW 1", 0
CD_06:  DB "SIGHT: PLAYED X2 DMG", 0
CD_07:  DB "SIGHT ENEMY 10 DMG", 0
CD_08:  DB "GAIN +10 DEF", 0
CD_09:  DB "DOUBLE CURRENT DEF", 0
CD_10:  DB "ADJ DMG = CURRENT DEF", 0
CD_11:  DB "DEF+5, COUNTER 3 DMG", 0
CD_12:  DB "TORCH-5, ALL VIS 12 DMG", 0
CD_13:  DB "TORCH<=10: X2 DMG TURN", 0
CD_14:  DB "ADJ 4 DMG + HEAL 2 HP", 0
CD_15:  DB "NEXT TURN +2 MP", 0

; Card Short Descriptions (Upgraded +)
CARD_DESC_UPG:
        DW CU_00, CU_01, CU_02, CU_03
        DW CU_04, CU_05, CU_06, CU_07
        DW CU_08, CU_09, CU_10, CU_11
        DW CU_12, CU_13, CU_14, CU_15

CU_00:  DB "ADJ ATK+5 (8) DMG", 0
CU_01:  DB "GAIN +7 DEF THIS TURN", 0
CU_02:  DB "SIGHT ENEMY 6 DMG", 0
CU_03:  DB "TORCH +14 (EXHAUST)", 0
CU_04:  DB "DRAW 1 CARD + MP+1", 0
CU_05:  DB "HP-1, MP+2, DRAW 1", 0
CU_06:  DB "SIGHT: PLAYED X3 DMG", 0
CU_07:  DB "SIGHT ENEMY 15 DMG", 0
CU_08:  DB "GAIN +14 DEF", 0
CU_09:  DB "0MP: DOUBLE CURRENT DEF", 0
CU_10:  DB "0MP: ADJ DMG = DEF", 0
CU_11:  DB "DEF+8, COUNTER 5 DMG", 0
CU_12:  DB "TORCH-4, ALL VIS 16 DMG", 0
CU_13:  DB "TORCH<=15: X2 DMG TURN", 0
CU_14:  DB "ADJ 6 DMG + HEAL 3 HP", 0
CU_15:  DB "0MP: NEXT TURN +2 MP", 0

; Relic Names (max 14 chars)
RELIC_NAME_PTRS:
        DW RN_0, RN_1, RN_2, RN_3
RN_0:   DB "BLUE CRYSTAL", 0
RN_1:   DB "BROKEN SHIELD", 0
RN_2:   DB "OIL FLASK", 0
RN_3:   DB "BLOOD RING", 0

; Enemy Names
ENEMY_NAME_PTRS:
        DW EN_0, EN_1, EN_2, EN_3, EN_4
EN_0:   DB "SLIME", 0
EN_1:   DB "GOBLIN", 0
EN_2:   DB "KNIGHT", 0
EN_3:   DB "ELITE WARDEN", 0
EN_4:   DB "DREAD LORD", 0

; Biome Names (4 zones across B1F..B10F)
BIOME_NAMES:
        DW BN_0, BN_1, BN_2, BN_3
BN_0:   DB "RUINED CRYPT", 0
BN_1:   DB "DEEP CAVERN ", 0
BN_2:   DB "IRON KEEP   ", 0
BN_3:   DB "DREAD SANCT ", 0

; Biome Wall Color Tables (SCREEN 2 per-line colors)
BIOME_WALL_CT:
        DB 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1 ; B1-3F White
        DB 0x71, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0xF1, 0x71 ; B4-6F Cyan/White
        DB 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1, 0xB1 ; B7-9F Lt Yellow
        DB 0x91, 0x91, 0x91, 0x91, 0x91, 0x91, 0x91, 0x91 ; B10F Lt Red

DIM_WALL_TBL:
        DB 0x0D, 0x0E, 0x9D, 0x9E, 0xA5, 0xA6, 0xA7, 0xA8
        DB 0xAF, 0xCA, 0xCB, 0xCC, 0xCD, 0xCE, 0xCF, 0x69

; Title, Menus & System Strings
STR_TITLE_0:    DB "NOVA: DEEP CAVE", 0
STR_TITLE_1:    DB "DECKBUILDER ROGUELITE POC", 0
STR_TITLE_2:    DB "B1F - B10F MSX1 SCREEN 2", 0
STR_TITLE_3:    DB "ARROWS:MOVE/ATK  Z/X/C:CARDS", 0
STR_TITLE_4:    DB "SPACE/S:END TURN  V:DETAILS", 0
STR_TITLE_5:    DB "PRESS Z OR SPACE TO START", 0

STR_WPN_OAK:    DB " OAK STAFF        ", 0
STR_NO_RELIC:   DB " NO RELIC         ", 0

STR_LOG_WELCOME: DB "NOVA ENTERS DEEP CAVE B1F! WALK FREE, FIGHT WITH CARDS.", 0
STR_LOG_GUIDE:   DB "REACH B10F & DEFEAT DREAD LORD. PRESS V FOR DETAILS.", 0
STR_LOG_ENCOUNT: DB "ENEMY SPOTTED! YOUR TURN FIRST (Z/X/C CARDS).", 0
STR_LOG_NO_MP:   DB "NOT ENOUGH MP FOR THAT CARD.", 0
STR_LOG_NO_ADJ:  DB "NO ADJACENT ENEMY IN RANGE.", 0
STR_LOG_NO_VIS:  DB "NO VISIBLE ENEMY IN SIGHT.", 0
STR_LOG_NO_TORCH: DB "NOT ENOUGH TORCH FUEL.", 0
STR_LOG_LOW_HP:  DB "HP TOO LOW FOR MANA TAP.", 0
STR_LOG_DARK_FAIL: DB "TORCH TOO HIGH FOR DARK PACT.", 0
STR_LOG_DARK_OK: DB "DARK PACT! ALL DAMAGE X2 THIS TURN!", 0
STR_LOG_BLUE_C:  DB "BLUE CRYSTAL TRIGGERS: +1 MP!", 0
STR_LOG_BLOOD_R: DB "BLOOD RING: +2 HP!", 0
STR_LOG_TORCH_DMG: DB "DARKNESS BURNS! TORCH 0: -1 HP!", 0
STR_LOG_ENDTURN: DB "TURN ENDED. HAND CYCLED & MP REFILLED.", 0
STR_LOG_CHEST:   DB "OPENED CHEST: +15 SHARDS!", 0
STR_LOG_SHARD:   DB "PICKED UP +8 SHARDS.", 0
STR_LOG_BOSS_ENT: DB "B10F: DREAD LORD AWAITS! (HP 70)", 0
STR_LOG_ELITE_DROP: DB "ELITE DEFEATED! RELIC GAINED +15 SHARDS!", 0
STR_LOG_NO_SHD:  DB "NOT ENOUGH SHARDS!", 0
STR_LOG_MIN_DK:  DB "CANNOT PURGE BELOW 3 CARDS.", 0
STR_LOG_ALREADY_UPG: DB "CARD IS ALREADY UPGRADED (+).", 0

STR_INTENT_NONE: DB "NO ENEMY IN SIGHT. ARROWS:MOVE Z/X/C:CARD V:INFO", 0

STR_RWD_HDR:    DB "FLOOR CLEARED! PICK 1 CARD:", 0
STR_RWD_SKIP:   DB "SKIP (+10 SHARDS)", 0
STR_RWD_HLP:    DB "UP/DN:SELECT  Z/SPC:PICK", 0

STR_ALT_HDR:    DB "ANCIENT ALTAR", 0
STR_ALT_OPT0:   DB "PURGE CARD   (30 SHARDS)", 0
STR_ALT_OPT1:   DB "UPGRADE CARD (25 SHARDS)", 0
STR_ALT_OPT2:   DB "LEAVE ALTAR", 0
STR_ALT_PICK_P: DB "PICK CARD TO PURGE (X:BACK)", 0
STR_ALT_PICK_U: DB "PICK CARD TO UPGRADE (X:BK)", 0

STR_BC_HDR:     DB "B10F DREAD LORD DEFEATED!", 0
STR_BC_SUB:     DB "CHOOSE YOUR FATE:", 0
STR_BC_OPT0:    DB "RETURN TO SURFACE (CONFIRM)", 0
STR_BC_OPT1:    DB "DESCEND DEEPER (B11F+ LOCK)", 0
STR_BC_DESC0:   DB "LOCK UNLOCKS & END POC RUN", 0
STR_BC_DESC1:   DB "KEEP DECK & CHALLENGE ABYSS", 0

STR_GAMEOVER:   DB "YOU FELL IN THE DEEP CAVE", 0
STR_VIC_RET:    DB "RETURNED TO SURFACE!", 0
STR_VIC_DEEP:   DB "POC COMPLETE: ABYSS AWAITS!", 0
STR_SUM_FLR:    DB "FLOOR REACHED: B", 0
STR_SUM_TRN:    DB "TURNS TAKEN  : ", 0
STR_SUM_KIL:    DB "ENEMIES SLAIN: ", 0
STR_SUM_CRD:    DB "CARDS PLAYED : ", 0
STR_PRESS_RET:  DB "PRESS Z OR SPACE FOR TITLE", 0

; ============================================================================
; Binary Graphics Assets (reused cleanly from build/*.bin)
; ============================================================================
ASSETS_TILES_COMMON:
        INCBIN "../build/tiles_common.bin"
ASSETS_TILE_COLORS:
        INCBIN "../build/tile_colors.bin"
ASSETS_BIOMES:
        INCBIN "../build/biomes.bin"
ASSETS_FONT4X6:
        INCBIN "../build/font4x6.bin"
ASSETS_SPRITES:
        INCBIN "../build/sprites.bin"
