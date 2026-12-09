; ============================================================================
; NOVA: DEEP CAVE (PoC) - Core Gameplay, Combat, Enemy AI/Intents & Menus
; ============================================================================

START_NEW_RUN:
        ; Initialize Player Stats (Balanced PoC: HP 25/25, MP 3/3, TORCH 30/30, ATK 3)
        LD A, 25
        LD (P_HP), A
        LD (P_MAX_HP), A
        LD A, 3
        LD (P_MP), A
        LD (P_MAX_MP), A
        LD A, 30
        LD (P_TORCH), A
        LD (P_MAX_TORCH), A
        LD A, 3
        LD (P_ATK), A
        XOR A
        LD (P_DEF), A
        LD (P_RELICS), A
        LD (P_FLOOR), A
        LD (P_FOCUS_NEXT), A
        LD (DETAIL_MODE), A
        LD (POP0_TIMER), A
        LD (POP1_TIMER), A
        LD (FX_TIMER), A
        LD HL, 0
        LD (P_SHARDS), HL
        LD (P_TURNS), HL
        LD (P_KILLS), HL
        LD (P_CARDS_TOTAL), HL

        CALL DECK_INIT_STARTER
        CALL DRAW_HUD_FRAME
        CALL LOG_CLEAR

        LD HL, STR_LOG_WELCOME
        CALL LOG_PUSH
        LD HL, STR_LOG_GUIDE
        CALL LOG_PUSH

        CALL ENTER_FLOOR
        RET

ENTER_FLOOR:
        LD A, ST_PLAY
        LD (GAME_STATE), A
        XOR A
        LD (DETAIL_MODE), A
        LD (IN_COMBAT), A
        CALL UPLOAD_BIOME_WALLS
        CALL GEN_FLOOR
        CALL CLEAR_VIS_MAP
        CALL DECK_START_FLOOR
        CALL DECK_TURN_START

        LD A, (P_FLOOR)
        CP 9
        JR NZ, .EF_REND
        LD HL, STR_LOG_BOSS_ENT
        CALL LOG_PUSH
.EF_REND:
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_INTENT_BAR
        CALL UPDATE_SPRITES
        RET

; ============================================================================
; Main Play Tick (Free-action Cards Z/X/C, Detail V, End Turn SPC/S, Move Arrows)
; ============================================================================
TICK_PLAY:
        ; Debug Hotkeys (if DEBUG_MODE == 1)
        LD A, DEBUG_MODE
        OR A
        JR Z, .TP_INPUT
        LD A, (DBG_BTN_TRIG)
        BIT 0, A ; F1: Next Floor via Reward
        JR Z, .TP_DF2
        LD A, (P_FLOOR)
        CP 9
        JR NC, .TP_DF2
        CALL OPEN_REWARD
        RET
.TP_DF2:
        BIT 1, A ; F2: +50 SHARDS & Full HP/TORCH
        JR Z, .TP_DF3
        LD HL, (P_SHARDS)
        LD DE, 50
        ADD HL, DE
        LD (P_SHARDS), HL
        LD A, (P_MAX_HP)
        LD (P_HP), A
        LD A, (P_MAX_TORCH)
        LD (P_TORCH), A
        CALL UPDATE_HUD
        RET
.TP_DF3:
        BIT 2, A ; F3: Grant next unowned Relic
        JR Z, .TP_DF4
        CALL GRANT_NEXT_RELIC
        CALL UPDATE_HUD
        RET
.TP_DF4:
        BIT 3, A ; F4: Jump straight to B10F Boss Arena!
        JR Z, .TP_INPUT
        LD A, 9
        LD (P_FLOOR), A
        CALL ENTER_FLOOR
        RET

.TP_INPUT:
        ; Check V key (bit 3): Toggle Detail Inspector (free, no turn cost)
        LD A, (INPUT_BTN_TRIG)
        BIT 3, A
        JR Z, .TP_CARDS
        LD A, (DETAIL_MODE)
        XOR 1
        LD (DETAIL_MODE), A
        OR A
        JR Z, .TP_V_OFF
        CALL RENDER_DETAIL_VIEW
        RET
.TP_V_OFF:
        CALL LOG_REDRAW_ALL
        CALL UPDATE_INTENT_BAR
        RET

.TP_CARDS:
        ; Z (bit 0) -> Hand Slot 0
        BIT 0, A
        JR Z, .TP_C1
        XOR A
        CALL PLAY_HAND_SLOT
        RET
.TP_C1:
        ; X (bit 1) -> Hand Slot 1
        BIT 1, A
        JR Z, .TP_C2
        LD A, 1
        CALL PLAY_HAND_SLOT
        RET
.TP_C2:
        ; C (bit 2) -> Hand Slot 2
        BIT 2, A
        JR Z, .TP_ENDT
        LD A, 2
        CALL PLAY_HAND_SLOT
        RET

.TP_ENDT:
        ; SPACE / S / RETURN (bit 4) -> End Turn & Cycle Hand
        BIT 4, A
        JR Z, .TP_MOVE
        XOR A
        LD (DETAIL_MODE), A
        LD HL, STR_LOG_ENDTURN
        CALL LOG_PUSH
        CALL END_PLAYER_TURN
        RET

.TP_MOVE:
        LD A, (INPUT_DIR_TRIG)
        OR A
        RET Z
        LD B, A ; save dir BEFORE clearing DETAIL_MODE!
        XOR A
        LD (DETAIL_MODE), A

        ; Compute target (D=nx, E=ny) from dir B (1=U, 2=R, 3=D, 4=L)
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, B
        CP 1
        JR NZ, .TM_R
        DEC E
        LD A, 0
        LD (P_DIR), A
        JR .TM_CHK
.TM_R:
        CP 2
        JR NZ, .TM_D
        INC D
        LD A, 1
        LD (P_DIR), A
        JR .TM_CHK
.TM_D:
        CP 3
        JR NZ, .TM_L
        INC E
        LD A, 2
        LD (P_DIR), A
        JR .TM_CHK
.TM_L:
        DEC D
        LD A, 3
        LD (P_DIR), A

.TM_CHK:
        ; Bounds check (0..20, 0..18)
        LD A, D
        CP PF_W
        RET NC
        LD A, E
        CP PF_H
        RET NC

        ; Check if an enemy occupies (D, E) -> Bump Attack!
        CALL FIND_ENEMY_AT_DE
        JR NC, .TM_TILE
        ; Melee attack IX for P_ATK damage!
        LD A, (P_ATK)
        CALL DEAL_CARD_DMG_TO_IX
        LD A, (GAME_STATE)
        CP ST_PLAY
        RET NZ ; boss defeated!
        CALL END_PLAYER_TURN
        RET

.TM_TILE:
        ; Check tile walkability
        CALL GET_GRID_PTR
        LD A, (HL)
        LD C, A
        AND 0xF0
        CP 0x80
        RET Z ; wall
        LD A, C
        CP T_PILLAR
        RET Z ; pillar

        ; Move NOVA to (D, E)
        LD A, D
        LD (P_X), A
        LD A, E
        LD (P_Y), A
        LD A, (P_STEP_ANIM)
        XOR 1
        LD (P_STEP_ANIM), A

        ; Check tile interactions
        LD A, C
        CP T_CHEST_C
        JR NZ, .TM_SHD
        LD (HL), T_CHEST_O
        LD HL, (P_SHARDS)
        LD DE, 15
        ADD HL, DE
        LD (P_SHARDS), HL
        LD HL, STR_LOG_CHEST
        CALL LOG_PUSH
        JR .TM_ENDT

.TM_SHD:
        CP T_SHARD
        JR NZ, .TM_ALT
        LD (HL), T_FLOOR
        LD HL, (P_SHARDS)
        LD DE, 8
        ADD HL, DE
        LD (P_SHARDS), HL
        LD HL, STR_LOG_SHARD
        CALL LOG_PUSH
        JR .TM_ENDT

.TM_ALT:
        CP T_ALTAR
        JR NZ, .TM_STR
        CALL RENDER_ROOM
        CALL UPDATE_SPRITES
        CALL OPEN_ALTAR
        RET

.TM_STR:
        CP T_STAIRS
        JR NZ, .TM_ENDT
        CALL OPEN_REWARD
        RET

.TM_ENDT:
        ; Direction B: Snappy Exploration vs Tactical Combat!
        ; Update FOV first to check if any enemy is visible
        CALL COMPUTE_FOV
        CALL FIND_VIS_ENEMY
        JR C, .TM_IN_SIGHT
        ; No enemy visible -> Snappy Exploration! (No hand churn, no enemy turn, TORCH -1 every 4 steps)
        XOR A
        LD (IN_COMBAT), A
        LD HL, (P_TURNS)
        INC HL
        LD (P_TURNS), HL
        LD A, L
        AND 0x03
        JR NZ, .TM_EXP_DRW
        LD A, (P_TORCH)
        OR A
        JR Z, .TM_EXP_DRW
        DEC A
        LD (P_TORCH), A
.TM_EXP_DRW:
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_INTENT_BAR
        CALL UPDATE_SPRITES
        RET

.TM_IN_SIGHT:
        LD A, (IN_COMBAT)
        OR A
        JR NZ, .TM_COMBAT_STEP
        ; First sight (Encounter)! Guarantee Player goes FIRST with full MP (zero ambush hits!)
        LD A, 1
        LD (IN_COMBAT), A
        LD A, (P_MAX_MP)
        LD (P_MP), A
        LD HL, STR_LOG_ENCOUNT
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_INTENT_BAR
        CALL UPDATE_SPRITES
        RET

.TM_COMBAT_STEP:
        CALL END_PLAYER_TURN
        RET

; ============================================================================
; End Player Turn: TRN+1, TORCH-1 (or -1 HP at 0), Enemy Turns, Next Turn Draw
; ============================================================================
END_PLAYER_TURN:
        ; Increment turns
        LD HL, (P_TURNS)
        INC HL
        LD (P_TURNS), HL

        ; Torch ticks once every 2 turns (30 TORCH = 60 turns per floor!)
        LD A, L
        BIT 0, A
        JR Z, .EPT_ENEMIES
        LD A, (P_TORCH)
        OR A
        JR Z, .EPT_DARK
        DEC A
        LD (P_TORCH), A
        JR .EPT_ENEMIES
.EPT_DARK:
        LD HL, STR_LOG_TORCH_DMG
        CALL LOG_PUSH
        LD A, (P_HP)
        OR A
        JR Z, .EPT_DEAD
        DEC A
        LD (P_HP), A
        JR Z, .EPT_DEAD

.EPT_ENEMIES:
        CALL RUN_ENEMY_TURNS
        LD A, (P_HP)
        OR A
        JR Z, .EPT_DEAD
        LD A, (GAME_STATE)
        CP ST_PLAY
        RET NZ

        ; Start next player turn (DEF reset/carry, MP refill, Redraw 3)
        CALL DECK_TURN_START
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_INTENT_BAR
        CALL UPDATE_SPRITES
        RET

.EPT_DEAD:
        LD A, ST_GAMEOVER
        LD (GAME_STATE), A
        CALL DRAW_GAMEOVER
        RET

; ============================================================================
; Combat & Targeting Helpers
; ============================================================================
; Deal A damage (x2 if P_DARK_MULT != 0) to enemy IX (absorbs cur_def first).
; Handles floating popup, enemy death, SHARDS, BLOOD RING, Elite Relic, Boss Clear!
DEAL_CARD_DMG_TO_IX:
        PUSH IX
        ; Apply DARK PACT x2 multiplier
        LD B, A
        LD A, (P_DARK_MULT)
        OR A
        LD A, B
        JR Z, .DCD_NOMUL
        ADD A, A
        CP 99
        JR C, .DCD_NOMUL
        LD A, 99
.DCD_NOMUL:
        LD B, A ; raw dmg
        ; Absorb with enemy cur_def (IX+7)
        LD A, (IX+7)
        OR A
        JR Z, .DCD_HP
        CP B
        JR NC, .DCD_ALLBLK
        ; Partial block
        LD C, A
        LD (IX+7), 0
        LD A, B
        SUB C
        LD B, A
        JR .DCD_HP
.DCD_ALLBLK:
        SUB B
        LD (IX+7), A
        LD B, 0

.DCD_HP:
        ; Visual FX & popup on enemy
        LD A, (IX+2)
        LD (FX_X), A
        LD A, (IX+3)
        LD (FX_Y), A
        LD A, 2
        LD (FX_TYPE), A
        LD A, 8
        LD (FX_TIMER), A

        LD A, B
        OR A
        JR Z, .DCD_BLKLOG
        PUSH BC
        LD D, (IX+2)
        LD E, (IX+3)
        LD B, '-'
        LD C, 0
        CALL SPAWN_POPUP
        POP BC

        ; Subtract from enemy HP (IX+4)
        LD A, (IX+4)
        CP B
        JR Z, .DCD_KILL
        JR C, .DCD_KILL
        SUB B
        LD (IX+4), A
        ; Log hit: "HIT <ENEMY> FOR # DMG!"
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD A, B
        LD (FMT_NUM), A
        LD HL, STR_LOG_HIT
        CALL LOG_PUSH_FMT
        POP IX
        RET

.DCD_BLKLOG:
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD HL, STR_LOG_EBLK
        CALL LOG_PUSH_FMT
        POP IX
        RET

.DCD_KILL:
        LD (IX+4), 0
        LD (IX+0), 0 ; dead!
        LD HL, (P_KILLS)
        INC HL
        LD (P_KILLS), HL
        ; Award SHARDS
        LD L, (IX+11)
        LD H, 0
        LD DE, (P_SHARDS)
        ADD HL, DE
        LD (P_SHARDS), HL

        ; Log kill
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD A, (IX+11)
        LD (FMT_NUM), A
        LD HL, STR_LOG_KILL
        CALL LOG_PUSH_FMT

        ; Check BLOOD RING relic (+2 HP on kill)
        LD A, (P_RELICS)
        AND RLC_BLOOD_RING
        JR Z, .DCD_CHKEL
        LD A, (P_HP)
        ADD A, 2
        LD B, A
        LD A, (P_MAX_HP)
        CP B
        JR NC, .DCD_BROK
        LD B, A
.DCD_BROK:
        LD A, B
        LD (P_HP), A
        LD HL, STR_LOG_BLOOD_R
        CALL LOG_PUSH

.DCD_CHKEL:
        ; Check Elite Relic drop (flags bit 0)
        BIT 0, (IX+12)
        JR Z, .DCD_CHKBOSS
        CALL GRANT_NEXT_RELIC
        LD HL, STR_LOG_ELITE_DROP
        CALL LOG_PUSH

.DCD_CHKBOSS:
        ; Check B10F Boss defeated (flags bit 1)!
        BIT 1, (IX+12)
        JR Z, .DCD_CHK_OUT
        POP IX
        CALL OPEN_BOSS_CLEAR
        RET
.DCD_CHK_OUT:
        ; If no more visible enemies remain, exit combat back to snappy exploration!
        CALL FIND_VIS_ENEMY
        JR C, .DCD_DONE
        XOR A
        LD (IN_COMBAT), A
.DCD_DONE:
        POP IX
        RET

; Grant first unowned relic (bit0..bit3)
GRANT_NEXT_RELIC:
        LD A, (P_RELICS)
        BIT 0, A
        JR Z, .GNR_0
        BIT 1, A
        JR Z, .GNR_1
        BIT 2, A
        JR Z, .GNR_2
        BIT 3, A
        JR Z, .GNR_3
        RET
.GNR_0:
        OR RLC_BLUE_CRYS
        LD (P_RELICS), A
        RET
.GNR_1:
        OR RLC_BRK_SHLD
        LD (P_RELICS), A
        RET
.GNR_2:
        OR RLC_OIL_FLASK
        LD (P_RELICS), A
        RET
.GNR_3:
        OR RLC_BLOOD_RING
        LD (P_RELICS), A
        RET

; Distance from NOVA (P_X, P_Y) to enemy IX (accounts for 2x2 Boss footprint!) -> A
ENEMY_DIST_TO_NOVA:
        ; For 2x2 boss (bit1 of IX+12), clamp NOVA coords to [x..x+1], [y..y+1]
        BIT 1, (IX+12)
        JR NZ, .EDN_BOSS
        LD A, (P_X)
        SUB (IX+2)
        JR NC, .EDN_DX
        NEG
.EDN_DX:
        LD B, A
        LD A, (P_Y)
        SUB (IX+3)
        JR NC, .EDN_DY
        NEG
.EDN_DY:
        ADD A, B
        RET
.EDN_BOSS:
        ; dx = 0 if P_X in [x, x+1], else min dist
        LD A, (P_X)
        LD C, (IX+2)
        CP C
        JR C, .EB_XL
        INC C
        CP C
        JR Z, .EB_X0
        JR C, .EB_X0
        SUB C
        LD B, A
        JR .EB_Y
.EB_XL:
        LD A, C
        LD C, (P_X)
        SUB C
        LD B, A
        JR .EB_Y
.EB_X0:
        LD B, 0
.EB_Y:
        LD A, (P_Y)
        LD C, (IX+3)
        CP C
        JR C, .EB_YL
        INC C
        CP C
        JR Z, .EB_Y0
        JR C, .EB_Y0
        SUB C
        ADD A, B
        RET
.EB_YL:
        LD A, C
        LD C, (P_Y)
        SUB C
        ADD A, B
        RET
.EB_Y0:
        LD A, B
        RET

; Find alive enemy occupying (D, E) -> Carry=1 & IX=enemy, else Carry=0
FIND_ENEMY_AT_DE:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.FEA_LP:
        LD A, (IX+0)
        OR A
        JR Z, .FEA_NX
        BIT 1, (IX+12)
        JR NZ, .FEA_BOSS
        LD A, (IX+2)
        CP D
        JR NZ, .FEA_NX
        LD A, (IX+3)
        CP E
        JR NZ, .FEA_NX
        SCF
        RET
.FEA_BOSS:
        ; Check D in [x, x+1] and E in [y, y+1]
        LD A, D
        SUB (IX+2)
        CP 2
        JR NC, .FEA_NX
        LD A, E
        SUB (IX+3)
        CP 2
        JR NC, .FEA_NX
        SCF
        RET
.FEA_NX:
        PUSH DE
        LD DE, 16
        ADD IX, DE
        POP DE
        DJNZ .FEA_LP
        OR A
        RET

; Find adjacent alive enemy (dist == 1) -> Carry=1 & IX=enemy
FIND_ADJ_ENEMY:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.FAD_LP:
        LD A, (IX+0)
        OR A
        JR Z, .FAD_NX
        PUSH BC
        CALL ENEMY_DIST_TO_NOVA
        POP BC
        CP 1
        JR NZ, .FAD_NX
        SCF
        RET
.FAD_NX:
        LD DE, 16
        ADD IX, DE
        DJNZ .FAD_LP
        OR A
        RET

; Find nearest visible alive enemy (VIS_MAP == 0xFF) -> Carry=1 & IX=enemy, A=slot
FIND_VIS_ENEMY:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
        LD C, 0 ; slot idx
        LD A, 0xFF
        LD (TEMP_D), A ; best_dist
        LD (TARGET_SLOT), A
        LD HL, 0
        LD (TEMP_HL), HL
.FVE_LP:
        LD A, (IX+0)
        OR A
        JR Z, .FVE_NX
        ; Check if visible (for 2x2 boss, check top-left or any of its 4 tiles)
        PUSH BC
        LD D, (IX+2)
        LD A, (IX+3)
        CALL GET_VIS_PTR
        LD A, (HL)
        CP 0xFF
        JR Z, .FVE_ISV
        BIT 1, (IX+12)
        JR Z, .FVE_NOTV
        ; Check bottom-right of 2x2 boss too
        LD D, (IX+2)
        INC D
        LD A, (IX+3)
        INC A
        CALL GET_VIS_PTR
        LD A, (HL)
        CP 0xFF
        JR NZ, .FVE_NOTV
.FVE_ISV:
        CALL ENEMY_DIST_TO_NOVA
        LD B, A
        LD A, (TEMP_D)
        CP B
        JR C, .FVE_NOTV
        JR Z, .FVE_NOTV
        LD A, B
        LD (TEMP_D), A
        LD (TEMP_HL), IX
        POP BC
        LD A, C
        LD (TARGET_SLOT), A
        JR .FVE_NX
.FVE_NOTV:
        POP BC
.FVE_NX:
        LD DE, 16
        ADD IX, DE
        INC C
        DJNZ .FVE_LP

        LD A, (TARGET_SLOT)
        CP 0xFF
        JR Z, .FVE_NONE
        LD IX, (TEMP_HL)
        SCF
        RET
.FVE_NONE:
        OR A
        RET

; ============================================================================
; Enemy AI & Pre-Computed Intent System
; ============================================================================
ENEMY_PICK_INTENT:
        LD A, (IX+1)
        CP ET_BOSS
        JR Z, .EPI_BOSS
        CP ET_KNIGHT
        JR Z, .EPI_KNT
        CP ET_ELITE
        JR Z, .EPI_KNT
        CP ET_SLIME
        JR NZ, .EPI_GOB
        ; SLIME alternates ATK 3 -> DEF +2 so B1F teaches intent reading immediately!
        BIT 0, (IX+10)
        JR Z, .EPI_GOB
        LD (IX+8), ACT_DEF
        LD (IX+9), 2
        RET
.EPI_GOB:
        LD (IX+8), ACT_ATK
        LD A, (IX+6)
        LD (IX+9), A
        RET

.EPI_KNT:
        ; KNIGHT / ELITE: 25% chance DEF +6 (or +8), else ATK
        CALL RNG_NEXT
        AND 0x03
        JR NZ, .EPI_ATK
        LD (IX+8), ACT_DEF
        LD A, (IX+1)
        CP ET_ELITE
        LD A, 6
        JR NZ, .EPI_DWR
        LD A, 8
.EPI_DWR:
        LD (IX+9), A
        RET
.EPI_ATK:
        LD (IX+8), ACT_ATK
        LD A, (IX+6)
        LD (IX+9), A
        RET

.EPI_BOSS:
        ; B10F DREAD LORD 4-turn rotation:
        ; Phase 0: ATK 10 -> Phase 1: DEF +10 -> Phase 2: CHARGE -> Phase 3: HEAVY ATK 18
        LD A, (IX+10)
        AND 0x03
        CP 0
        JR Z, .EPB_0
        CP 1
        JR Z, .EPB_1
        CP 2
        JR Z, .EPB_2
        ; Phase 3: ATK 18
        LD (IX+8), ACT_HEAVY
        LD (IX+9), 18
        RET
.EPB_0:
        LD (IX+8), ACT_ATK
        LD (IX+9), 10
        RET
.EPB_1:
        LD (IX+8), ACT_DEF
        LD (IX+9), 10
        RET
.EPB_2:
        LD (IX+8), ACT_CHARGE
        LD (IX+9), 18
        RET

; Run all alive enemies' turns
RUN_ENEMY_TURNS:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.RET_LP:
        PUSH BC
        LD A, (IX+0)
        OR A
        JP Z, .RET_NX

        ; Reset enemy's own DEF at start of its turn
        LD (IX+7), 0

        ; Check distance to NOVA
        CALL ENEMY_DIST_TO_NOVA
        CP 1
        JR Z, .RET_ACT_ADJ

        ; Not adjacent: if distance > 6, sleep (prevents cross-map swarming)
        CP 7
        JP NC, .RET_NX

        ; If Boss/Knight intent is DEF or CHARGE, execute it in place!
        LD A, (IX+8)
        CP ACT_DEF
        JR Z, .RET_DO_DEF
        CP ACT_CHARGE
        JR Z, .RET_DO_CHG

        ; Otherwise chase 1 step toward NOVA (normal 1x1 enemies & 2x2 Boss)
        CALL ENEMY_STEP_TOWARD_NOVA
        ; Advance boss phase if boss moved while holding ATK? Keep ATK intent ready!
        JP .RET_NX

.RET_ACT_ADJ:
        LD A, (IX+8)
        CP ACT_DEF
        JR Z, .RET_DO_DEF
        CP ACT_CHARGE
        JR Z, .RET_DO_CHG
        ; ACT_ATK or ACT_HEAVY: attack NOVA for (IX+9) damage!
        LD A, (IX+9)
        CALL ENEMY_ATTACK_NOVA
        JR .RET_NEXT_INT

.RET_DO_DEF:
        LD A, (IX+9)
        LD (IX+7), A
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD A, (IX+9)
        LD (FMT_NUM), A
        LD HL, STR_LOG_EDEF
        CALL LOG_PUSH_FMT
        JR .RET_NEXT_INT

.RET_DO_CHG:
        LD HL, STR_LOG_ECHG
        CALL LOG_PUSH
        ; fall through to advance phase -> next turn is ATK 18!

.RET_NEXT_INT:
        ; Advance phase for Boss (0..3) and Slime (alternating ATK/DEF)
        LD A, (IX+10)
        INC A
        AND 0x03
        LD (IX+10), A
.RET_PI:
        CALL ENEMY_PICK_INTENT

.RET_NX:
        POP BC
        LD A, (P_HP)
        OR A
        RET Z ; stop if NOVA died
        LD A, (GAME_STATE)
        CP ST_PLAY
        RET NZ ; stop if boss died to SPIKE counter!
        LD DE, 16
        ADD IX, DE
        DEC B
        JP NZ, .RET_LP
        RET

; Enemy IX attacks NOVA for raw damage A (absorbed by P_DEF, triggers SPIKE GUARD counter!)
ENEMY_ATTACK_NOVA:
        LD B, A ; raw dmg
        LD A, (P_DEF)
        OR A
        JR Z, .EAN_HP
        CP B
        JR NC, .EAN_ALLBLK
        ; Partial block
        LD C, A
        XOR A
        LD (P_DEF), A
        LD A, B
        SUB C
        LD B, A
        JR .EAN_HP
.EAN_ALLBLK:
        SUB B
        LD (P_DEF), A
        LD B, 0
.EAN_HP:
        LD A, B
        OR A
        JR Z, .EAN_BLKLOG
        ; Damage NOVA HP
        PUSH BC
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, B
        LD B, '-'
        LD C, 1
        CALL SPAWN_POPUP
        POP BC

        LD A, (P_HP)
        CP B
        JR NC, .EAN_SUB
        XOR A
        JR .EAN_SHP
.EAN_SUB:
        SUB B
.EAN_SHP:
        LD (P_HP), A
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD A, B
        LD (FMT_NUM), A
        LD HL, STR_LOG_EHIT
        CALL LOG_PUSH_FMT
        JR .EAN_SPIKE

.EAN_BLKLOG:
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD HL, STR_LOG_PBLK
        CALL LOG_PUSH_FMT

.EAN_SPIKE:
        ; Check SPIKE GUARD counter-attack!
        LD A, (P_SPIKE_DMG)
        OR A
        RET Z
        CALL DEAL_CARD_DMG_TO_IX
        RET

; Move enemy IX 1 step closer to NOVA (tries X axis then Y axis)
ENEMY_STEP_TOWARD_NOVA:
        ; Try X step
        LD D, (IX+2)
        LD E, (IX+3)
        LD A, (P_X)
        CP D
        JR Z, .EST_Y
        JR C, .EST_XL
        INC D
        JR .EST_CHK_X
.EST_XL:
        DEC D
.EST_CHK_X:
        CALL CAN_ENEMY_MOVE_TO
        JR NC, .EST_Y
        LD (IX+2), D
        RET
.EST_Y:
        LD D, (IX+2)
        LD E, (IX+3)
        LD A, (P_Y)
        CP E
        RET Z
        JR C, .EST_YU
        INC E
        JR .EST_CHK_Y
.EST_YU:
        DEC E
.EST_CHK_Y:
        CALL CAN_ENEMY_MOVE_TO
        RET NC
        LD (IX+3), E
        RET

; Check if enemy IX can move to (D, E) -> Carry=1 if clear
CAN_ENEMY_MOVE_TO:
        ; Reject if NOVA is at (D, E)
        LD A, (P_X)
        CP D
        JR NZ, .CEM_G
        LD A, (P_Y)
        CP E
        JR Z, .CEM_NO
.CEM_G:
        CALL GET_GRID_PTR
        LD A, (HL)
        CALL IS_FLOOR_LIKE
        JR NC, .CEM_NO
        ; For 2x2 boss, also check (D+1,E), (D,E+1), (D+1,E+1)
        BIT 1, (IX+12)
        JR Z, .CEM_OCC
        PUSH DE
        INC D
        CALL GET_GRID_PTR
        LD A, (HL)
        CALL IS_FLOOR_LIKE
        POP DE
        JR NC, .CEM_NO
        PUSH DE
        INC E
        CALL GET_GRID_PTR
        LD A, (HL)
        CALL IS_FLOOR_LIKE
        POP DE
        JR NC, .CEM_NO
        PUSH DE
        INC D
        INC E
        CALL GET_GRID_PTR
        LD A, (HL)
        CALL IS_FLOOR_LIKE
        POP DE
        JR NC, .CEM_NO
        SCF
        RET
.CEM_OCC:
        ; Reject if another enemy is at (D, E)
        PUSH IX
        CALL FIND_ENEMY_AT_DE
        POP IX
        JR C, .CEM_NO
        SCF
        RET
.CEM_NO:
        OR A
        RET

; ============================================================================
; Card Reward Screen (3 Random Cards from Pool 4..15 + SKIP +10 SHARDS)
; ============================================================================
OPEN_REWARD:
        LD A, ST_REWARD
        LD (GAME_STATE), A
        XOR A
        LD (MENU_CUR), A

        ; Roll 3 distinct reward cards from IDs 4..15 (12 cards)
        CALL ROLL_REWARD_CARD
        LD (REWARD_CARDS + 0), A
.OR_R1:
        CALL ROLL_REWARD_CARD
        LD HL, REWARD_CARDS
        CP (HL)
        JR Z, .OR_R1
        LD (REWARD_CARDS + 1), A
.OR_R2:
        CALL ROLL_REWARD_CARD
        LD HL, REWARD_CARDS
        CP (HL)
        JR Z, .OR_R2
        INC HL
        CP (HL)
        JR Z, .OR_R2
        LD (REWARD_CARDS + 2), A

        CALL DRAW_REWARD_MENU
        RET

; Returns random card ID in 4..15
ROLL_REWARD_CARD:
        CALL RNG_NEXT
.RRC_M:
        CP 12
        JR C, .RRC_OK
        SUB 12
        JR .RRC_M
.RRC_OK:
        ADD A, 4
        RET

TICK_REWARD:
        LD A, (INPUT_DIR_TRIG)
        CP 1 ; Up
        JR NZ, .TR_DN
        LD A, (MENU_CUR)
        OR A
        JR Z, .TR_W3
        DEC A
        JR .TR_SV
.TR_W3:
        LD A, 3
        JR .TR_SV
.TR_DN:
        CP 3 ; Down
        JR NZ, .TR_CFM
        LD A, (MENU_CUR)
        INC A
        AND 0x03
.TR_SV:
        LD (MENU_CUR), A
        CALL DRAW_REWARD_MENU
        RET
.TR_CFM:
        LD A, (INPUT_BTN_TRIG)
        AND 0x11 ; Z or SPACE/RETURN
        RET Z
        LD A, (MENU_CUR)
        CP 3
        JR Z, .TR_SKIP
        ; Add selected card to DECK_MASTER!
        LD E, A
        LD D, 0
        LD HL, REWARD_CARDS
        ADD HL, DE
        LD A, (HL)
        CALL DECK_ADD_CARD
        JR .TR_NEXTF
.TR_SKIP:
        ; SKIP: +10 SHARDS!
        LD HL, (P_SHARDS)
        LD DE, 10
        ADD HL, DE
        LD (P_SHARDS), HL
.TR_NEXTF:
        ; Descend to next floor: heal HP +5 & restore TORCH (+8 base, +18 with OIL FLASK)
        LD A, (P_HP)
        ADD A, 5
        LD B, A
        LD A, (P_MAX_HP)
        CP B
        JR NC, .TR_HPOK
        LD B, A
.TR_HPOK:
        LD A, B
        LD (P_HP), A

        LD A, (P_TORCH)
        ADD A, 8
        LD B, A
        LD A, (P_RELICS)
        AND RLC_OIL_FLASK
        LD A, B
        JR Z, .TR_TCAP
        ADD A, 10
.TR_TCAP:
        LD B, A
        LD A, (P_MAX_TORCH)
        CP B
        JR NC, .TR_TOK
        LD B, A
.TR_TOK:
        LD A, B
        LD (P_TORCH), A

        LD A, (P_FLOOR)
        INC A
        LD (P_FLOOR), A
        CALL UPLOAD_ALL_COMMON_TILES
        CALL UPLOAD_TILE_COLORS
        CALL DRAW_HUD_FRAME
        CALL LOG_REDRAW_ALL
        CALL ENTER_FLOOR
        RET

; ============================================================================
; Ancient Altar Overlay (PURGE 30 SHARDS / UPGRADE 25 SHARDS)
; ============================================================================
OPEN_ALTAR:
        LD A, ST_ALTAR
        LD (GAME_STATE), A
        XOR A
        LD (ALTAR_SUB), A
        LD (MENU_CUR), A
        LD (ALTAR_SCROLL), A
        CALL DRAW_ALTAR_MENU
        RET

TICK_ALTAR:
        LD A, (ALTAR_SUB)
        OR A
        JP NZ, .TA_PICK

        ; Sub 0: Main Altar Menu (0=PURGE 30, 1=UPGRADE 25, 2=LEAVE)
        LD A, (INPUT_DIR_TRIG)
        CP 1
        JR NZ, .TA_DN
        LD A, (MENU_CUR)
        OR A
        JR Z, .TA_W2
        DEC A
        JR .TA_SV
.TA_W2:
        LD A, 2
        JR .TA_SV
.TA_DN:
        CP 3
        JR NZ, .TA_BTN
        LD A, (MENU_CUR)
        INC A
        CP 3
        JR C, .TA_SV
        XOR A
.TA_SV:
        LD (MENU_CUR), A
        CALL DRAW_ALTAR_MENU
        RET
.TA_BTN:
        LD A, (INPUT_BTN_TRIG)
        BIT 1, A ; X -> leave
        JP NZ, .TA_EXIT
        AND 0x11 ; Z or SPACE
        RET Z
        LD A, (MENU_CUR)
        CP 2
        JP Z, .TA_EXIT
        CP 0
        JR Z, .TA_TRY_P
        ; Try UPGRADE (25 SHARDS)
        LD HL, (P_SHARDS)
        LD DE, PRICE_UPGRADE
        OR A
        SBC HL, DE
        JR C, .TA_NOSHD
        LD A, 2
        LD (ALTAR_SUB), A
        XOR A
        LD (MENU_CUR), A
        LD (ALTAR_SCROLL), A
        CALL DRAW_ALTAR_MENU
        RET
.TA_TRY_P:
        ; Try PURGE (30 SHARDS & deck >= 4)
        LD A, (DECK_COUNT)
        CP 4
        JR NC, .TA_P_SHD
        LD HL, STR_LOG_MIN_DK
        CALL LOG_PUSH
        RET
.TA_P_SHD:
        LD HL, (P_SHARDS)
        LD DE, PRICE_PURGE
        OR A
        SBC HL, DE
        JR C, .TA_NOSHD
        LD A, 1
        LD (ALTAR_SUB), A
        XOR A
        LD (MENU_CUR), A
        LD (ALTAR_SCROLL), A
        CALL DRAW_ALTAR_MENU
        RET
.TA_NOSHD:
        LD HL, STR_LOG_NO_SHD
        CALL LOG_PUSH
        RET

.TA_PICK:
        ; Sub 1 (PURGE) or Sub 2 (UPGRADE): pick card index 0..DECK_COUNT-1
        LD A, (INPUT_BTN_TRIG)
        BIT 1, A ; X -> back to main altar menu
        JR Z, .TAP_DIR
        XOR A
        LD (ALTAR_SUB), A
        LD (MENU_CUR), A
        CALL DRAW_ALTAR_MENU
        RET
.TAP_DIR:
        LD A, (INPUT_DIR_TRIG)
        CP 1
        JR NZ, .TAP_DN
        LD A, (MENU_CUR)
        OR A
        RET Z
        DEC A
        LD (MENU_CUR), A
        LD B, A
        LD A, (ALTAR_SCROLL)
        CP B
        JR C, .TAP_DRW
        JR Z, .TAP_DRW
        LD A, B
        LD (ALTAR_SCROLL), A
        JR .TAP_DRW
.TAP_DN:
        CP 3
        JR NZ, .TAP_CFM
        LD A, (DECK_COUNT)
        DEC A
        LD B, A
        LD A, (MENU_CUR)
        CP B
        RET NC
        INC A
        LD (MENU_CUR), A
        ; Keep cursor within [scroll .. scroll+5]
        LD B, A
        LD A, (ALTAR_SCROLL)
        ADD A, 5
        CP B
        JR NC, .TAP_DRW
        LD A, B
        SUB 5
        LD (ALTAR_SCROLL), A
.TAP_DRW:
        CALL DRAW_ALTAR_MENU
        RET

.TAP_CFM:
        LD A, (INPUT_BTN_TRIG)
        AND 0x11
        RET Z
        LD A, (ALTAR_SUB)
        CP 1
        JR Z, .TAP_EXEC_P
        ; Execute UPGRADE on DECK_MASTER[MENU_CUR]
        LD A, (MENU_CUR)
        LD E, A
        LD D, 0
        LD HL, DECK_MASTER
        ADD HL, DE
        BIT 6, (HL)
        JR Z, .TAP_DO_U
        LD HL, STR_LOG_ALREADY_UPG
        CALL LOG_PUSH
        RET
.TAP_DO_U:
        SET 6, (HL)
        LD HL, (P_SHARDS)
        LD DE, PRICE_UPGRADE
        OR A
        SBC HL, DE
        LD (P_SHARDS), HL
        LD HL, STR_LOG_UPG_OK
        CALL LOG_PUSH
        JR .TA_EXIT

.TAP_EXEC_P:
        LD HL, (P_SHARDS)
        LD DE, PRICE_PURGE
        OR A
        SBC HL, DE
        LD (P_SHARDS), HL
        LD A, (MENU_CUR)
        CALL DECK_PURGE_INDEX
        LD HL, STR_LOG_PRG_OK
        CALL LOG_PUSH

.TA_EXIT:
        LD A, ST_PLAY
        LD (GAME_STATE), A
        CALL UPLOAD_ALL_COMMON_TILES
        CALL UPLOAD_TILE_COLORS
        CALL UPLOAD_BIOME_WALLS
        CALL DRAW_HUD_FRAME
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL LOG_REDRAW_ALL
        CALL UPDATE_INTENT_BAR
        CALL UPDATE_SPRITES
        RET

; ============================================================================
; B10F Boss Clear Choice Screen ("RETURN TO SURFACE" vs "DESCEND DEEPER")
; ============================================================================
OPEN_BOSS_CLEAR:
        LD A, ST_BOSS_CLEAR
        LD (GAME_STATE), A
        XOR A
        LD (MENU_CUR), A
        CALL DRAW_BOSS_CLEAR_MENU
        RET

TICK_BOSS_CLEAR:
        LD A, (INPUT_DIR_TRIG)
        CP 1
        JR Z, .TBC_TOG
        CP 3
        JR NZ, .TBC_CFM
.TBC_TOG:
        LD A, (MENU_CUR)
        XOR 1
        LD (MENU_CUR), A
        CALL DRAW_BOSS_CLEAR_MENU
        RET
.TBC_CFM:
        LD A, (INPUT_BTN_TRIG)
        AND 0x11
        RET Z
        LD A, (MENU_CUR)
        LD (BOSS_OUTCOME), A
        LD A, ST_VICTORY
        LD (GAME_STATE), A
        CALL DRAW_VICTORY
        RET

STR_LOG_HIT:    DB "HIT % FOR # DMG!", 0
STR_LOG_EBLK:   DB "% BLOCKED THE ATTACK!", 0
STR_LOG_KILL:   DB "DEFEATED %! +# SHARDS!", 0
STR_LOG_EHIT:   DB "% ATTACKS FOR # DMG!", 0
STR_LOG_PBLK:   DB "BLOCKED %'S ATTACK!", 0
STR_LOG_EDEF:   DB "% GAINS +# DEF!", 0
STR_LOG_ECHG:   DB "DREAD LORD CHARGES! NEXT: ATK 18!", 0
STR_LOG_PRG_OK: DB "ALTAR: CARD PURGED FROM DECK!", 0
STR_LOG_UPG_OK: DB "ALTAR: CARD UPGRADED TO (+)!", 0
