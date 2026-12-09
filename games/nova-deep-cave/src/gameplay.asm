; ============================================================================
; NOVA: HOLLOW CRYPT - Turn-Based Gameplay, Combat, Spells, AI & Altar Shop
; ============================================================================

START_NEW_GAME:
        ; Reset player stats
        LD A, 12
        LD (P_HP), A
        LD (P_MAX_HP), A
        LD A, 4
        LD (P_MP), A
        LD A, 6
        LD (P_MAX_MP), A
        LD A, 25
        LD (P_TORCH), A
        LD A, 30
        LD (P_MAX_TORCH), A
        LD A, 1
        LD (P_KEYS), A
        XOR A
        LD (P_BOSS_KEY), A
        LD HL, 0
        LD (P_SHARDS), HL
        LD (P_TURNS), HL
        LD (P_KILLS), HL
        LD A, 2
        LD (P_ATK), A
        XOR A
        LD (P_DEF), A
        LD (P_WPN), A
        LD (P_RELIC), A
        LD A, 28
        LD (P_TORCH), A
        LD A, 2
        LD (P_POTIONS), A
        LD (P_OILS), A
        LD (P_SPELLS), A ; bit0=SPARK unlocked
        XOR A
        LD (P_CUR_SPELL), A
        LD (P_FLOOR), A
        LD (FX_TIMER), A
        LD (POP0_TIMER), A
        LD (POP1_TIMER), A
        LD (P_EXP), A
        LD A, 1
        LD (P_LV), A
        LD (VISION_MODE), A ; Default: Wall-LOS + 18-step Glow ([T] toggles Memory)
        LD A, 10
        LD (P_NEXT_EXP), A

        CALL UPLOAD_BIOME_WALLS
        LD A, (GAME_MODE)
        OR A
        JR NZ, .SNG_99F
        CALL GEN_FLOOR
        CALL LOAD_ROOM
        CALL DRAW_HUD_FRAME
        CALL LOG_CLEAR
        LD HL, STR_LOG_WELCOME1
        CALL LOG_PUSH
        LD HL, STR_LOG_WELCOME2
        CALL LOG_PUSH
        LD HL, STR_LOG_WELCOME3
        CALL LOG_PUSH
        JR .SNG_FIN
.SNG_99F:
        CALL GEN_ABYSS_FLOOR
        CALL DRAW_HUD_FRAME
        CALL LOG_CLEAR
        LD HL, STR_LOG_ABYSS1
        CALL LOG_PUSH
        LD HL, STR_LOG_ABYSS2
        CALL LOG_PUSH
.SNG_FIN:

        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_SPRITES

        LD A, ST_PLAY
        LD (GAME_STATE), A
        RET

; Compute Total ATK (P_ATK + weapon bonus) -> A
GET_TOTAL_ATK:
        LD A, (P_WPN)
        LD E, A
        LD D, 0
        LD HL, WPN_ATK_TBL
        ADD HL, DE
        LD B, (HL)
        LD A, (P_ATK)
        ADD A, B
        RET

; Compute Total DEF (P_DEF + relic bonus) -> A
GET_TOTAL_DEF:
        LD A, (P_RELIC)
        LD E, A
        LD D, 0
        LD HL, RLC_DEF_TBL
        ADD HL, DE
        LD B, (HL)
        LD A, (P_DEF)
        ADD A, B
        RET

; ============================================================================
; Main Play State Tick
; ============================================================================
TICK_PLAY:
        ; Check Debug Mode Hotkeys F1..F5 (when DEBUG_MODE != 0)
        LD A, DEBUG_MODE
        OR A
        JR Z, .TP_NODBG
        LD A, (DBG_BTN_TRIG)
        OR A
        JP NZ, HANDLE_DEBUG_KEYS
.TP_NODBG:
        ; If player presses any button or direction while typewriter is active, flush it immediately
        LD A, (INPUT_BTN_TRIG)
        LD B, A
        LD A, (INPUT_DIR_TRIG)
        OR B
        JR Z, .TP_NO_FLUSH
        CALL LOG_FLUSH_TYPING
.TP_NO_FLUSH:
        ; Check Spell Cast [Z/SPACE]
        LD A, (INPUT_BTN_TRIG)
        BIT 0, A
        JP NZ, ACTION_CAST_SPELL
        ; Check Potion [X]
        BIT 1, A
        JP NZ, ACTION_USE_POTION
        ; Check Oil [C]
        BIT 2, A
        JP NZ, ACTION_USE_OIL
        ; Check Cycle Spell [V]
        BIT 3, A
        JP NZ, ACTION_CYCLE_SPELL
        ; Check Wait 1 Turn [S]
        BIT 4, A
        JP NZ, ACTION_WAIT
        ; Check Toggle Vision Mode [T] (free, does not consume turn!)
        BIT 5, A
        JP NZ, ACTION_TOGGLE_VISION

        ; Check Directional Input
        LD A, (INPUT_DIR_TRIG)
        OR A
        RET Z

        ; Compute target (nx, ny) in (D, E) and update facing P_DIR
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, (INPUT_DIR_TRIG)
        CP 1 ; Up
        JR NZ, .M_R
        DEC E
        LD A, 1
        LD (P_DIR), A
        JR .M_CHK
.M_R:
        CP 2 ; Right
        JR NZ, .M_D
        INC D
        LD A, 3
        LD (P_DIR), A
        JR .M_CHK
.M_D:
        CP 3 ; Down
        JR NZ, .M_L
        INC E
        XOR A
        LD (P_DIR), A
        JR .M_CHK
.M_L:
        DEC D
        LD A, 2
        LD (P_DIR), A

.M_CHK:
        LD (TEMP_A), DE ; TEMP_A=nx, TEMP_B=ny
        ; Toggle step animation
        LD HL, P_STEP_ANIM
        INC (HL)

        ; 1. Check if an alive enemy occupies (D, E)
        CALL FIND_ENEMY_AT
        JR NC, .CHK_TILE
        ; Bump-to-Attack enemy at IX!
        CALL PLAYER_ATTACK_ENEMY
        JP END_PLAYER_TURN

.CHK_TILE:
        LD DE, (TEMP_A)
        LD A, E ; y
        CALL GET_GRID_PTR ; HL = &ROOM_GRID[ny*21 + nx]
        LD A, (HL)

        ; Solid auto-tiled wall (0x80..0x8F) or pillar?
        LD B, A
        AND 0xF0
        CP 0x80
        RET Z
        LD A, B
        CP T_PILLAR
        RET Z

.NOT_CRACK:
        ; Locked Brass Door?
        CP T_DOOR_KEY
        JP Z, TRY_UNLOCK_BRASS_DOOR
        ; Locked Boss Door?
        CP T_DOOR_BOSS
        JP Z, TRY_UNLOCK_BOSS_DOOR
        ; Open Doorways (N/S/W/E) -> Flip Screen!
        CP T_DOOR_N
        JP Z, TRIGGER_FLIP_N
        CP T_DOOR_S
        JP Z, TRIGGER_FLIP_S
        CP T_DOOR_W
        JP Z, TRIGGER_FLIP_W
        CP T_DOOR_E
        JP Z, TRIGGER_FLIP_E
        ; Closed Chest?
        CP T_CHEST_C
        JP Z, TRY_OPEN_CHEST
        ; Lit Brazier?
        CP T_BRAZ_ON
        JP Z, USE_BRAZIER
        ; Altar?
        CP T_ALTAR
        JP Z, OPEN_ALTAR_MENU
        ; Stairs Down?
        CP T_STAIRS
        JP Z, DESCEND_STAIRS

        ; Otherwise walkable! Move NOVA to (nx, ny)
        LD DE, (TEMP_A)
        LD A, D
        LD (P_X), A
        LD A, E
        LD (P_Y), A
        LD A, SFX_STEP
        CALL PSG_PLAY_SFX

        ; Reload (P_X, P_Y) after PSG_PLAY_SFX (which clobbers DE/HL) to check pickup!
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_CRACK
        JR Z, .PASS_SECRET
        CP T_KEY
        JR Z, .PICK_KEY
        CP T_BOSSKEY
        JR Z, .PICK_BKEY
        CP T_POTION
        JR Z, .PICK_POT
        CP T_OIL
        JR Z, .PICK_OIL
        CP T_SHARD
        JR Z, .PICK_SHARD
        JP END_PLAYER_TURN

.PASS_SECRET:
        LD HL, STR_LOG_CRACK
        CALL LOG_PUSH
        JP END_PLAYER_TURN

.PICK_KEY:
        LD (HL), T_FLOOR
        CALL MARK_ROOM_ITEM_TAKEN
        LD HL, P_KEYS
        INC (HL)
        LD HL, STR_LOG_GOT_KEY
        CALL LOG_PUSH
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

.PICK_BKEY:
        LD (HL), T_FLOOR
        CALL MARK_ROOM_ITEM_TAKEN
        LD A, 1
        LD (P_BOSS_KEY), A
        LD HL, STR_LOG_GOT_BKEY
        CALL LOG_PUSH
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

.PICK_POT:
        LD (HL), T_FLOOR
        CALL MARK_ROOM_ITEM_TAKEN
        LD HL, P_POTIONS
        INC (HL)
        LD HL, STR_LOG_GOT_POT
        CALL LOG_PUSH
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

.PICK_OIL:
        LD (HL), T_FLOOR
        CALL MARK_ROOM_ITEM_TAKEN
        LD HL, P_OILS
        INC (HL)
        LD HL, STR_LOG_GOT_OIL
        CALL LOG_PUSH
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

.PICK_SHARD:
        LD (HL), T_FLOOR
        CALL MARK_ROOM_ITEM_TAKEN
        LD HL, (P_SHARDS)
        LD DE, 10
        ADD HL, DE
        LD (P_SHARDS), HL
        LD HL, STR_LOG_GOT_SHD
        CALL LOG_PUSH
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

MARK_ROOM_ITEM_TAKEN:
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        INC HL
        SET 3, (HL)
        RET

; ============================================================================
; Door Unlocking, Chests, Brazier, Stairs
; ============================================================================
TRY_UNLOCK_BRASS_DOOR:
        LD A, (P_KEYS)
        OR A
        JR NZ, .DO_UBD
        LD HL, STR_LOG_NEED_KEY
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.DO_UBD:
        DEC A
        LD (P_KEYS), A
        ; Check if interior locked door (1<=x<=19, 1<=y<=17) vs outer 4F room door
        LD DE, (TEMP_A)
        LD A, D
        OR A
        JR Z, .UBD_OUTER
        CP PF_W - 1
        JR Z, .UBD_OUTER
        LD A, E
        OR A
        JR Z, .UBD_OUTER
        CP PF_H - 1
        JR Z, .UBD_OUTER
        ; Interior locked door: simply open it into T_FLOOR in-place!
        LD A, E
        CALL GET_GRID_PTR
        LD (HL), T_FLOOR
        JR .UBD_CHARM
.UBD_OUTER:
        ; Clear lock bit in FLOOR_GRAPH for this room
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL ; locks_mask
        LD (HL), 0
        ; Replace door tile with open arrow & reload doorways cleanly
        LD DE, (TEMP_A)
        LD A, E
        CALL GET_GRID_PTR
        LD A, T_DOOR_N
        LD (HL), A
        CALL LOAD_ROOM
.UBD_CHARM:
        ; Key Charm relic bonus (HP +3)
        LD A, (P_RELIC)
        CP 4
        JR NZ, .UBD_LOG
        LD A, (P_HP)
        ADD A, 3
        LD B, A
        LD A, (P_MAX_HP)
        CP B
        JR NC, .UBD_HP
        LD B, A
.UBD_HP:
        LD A, B
        LD (P_HP), A
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, 3
        LD B, '+'
        LD C, 1
        CALL SPAWN_POPUP
.UBD_LOG:
        LD HL, STR_LOG_UNLOCKED
        CALL LOG_PUSH
        LD A, SFX_UNLOCK
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

TRY_UNLOCK_BOSS_DOOR:
        LD A, (P_BOSS_KEY)
        OR A
        JR NZ, .DO_UBOSS
        LD HL, STR_LOG_NEED_BKEY
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.DO_UBOSS:
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL
        INC HL ; boss_lock_mask
        LD (HL), 0
        CALL LOAD_ROOM
        LD HL, STR_LOG_BOSS_OPEN
        CALL LOG_PUSH
        LD A, SFX_UNLOCK
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

TRY_OPEN_CHEST:
        LD A, (P_KEYS)
        OR A
        JR NZ, .DO_CHEST
        LD HL, STR_LOG_CHEST_LOCK
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.DO_CHEST:
        DEC A
        LD (P_KEYS), A
        LD (HL), T_CHEST_O
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        INC HL
        SET 4, (HL) ; chest_open
        ; Reward: upgrade staff if < 5 AND grant next relic (1..5), plus BLINK/SHATTER
        LD A, (P_RELIC)
        CP 5
        JR NC, .CH_WPN_CHK
        INC A
        LD (P_RELIC), A
        CP 5 ; MANA CRYSTAL -> max_mp +2
        JR NZ, .CH_WPN_CHK
        LD A, (P_MAX_MP)
        ADD A, 2
        LD (P_MAX_MP), A
        LD (P_MP), A
.CH_WPN_CHK:
        LD A, (P_WPN)
        CP 5
        JR NC, .CH_SHD
        INC A
        LD (P_WPN), A
        ; Also unlock next spell!
        LD A, (P_SPELLS)
        BIT 1, A
        JR NZ, .CHK_SP2
        SET 1, A
        LD (P_SPELLS), A
        LD HL, STR_LOG_CHEST_BLINK
        JR .CH_DONE
.CHK_SP2:
        BIT 2, A
        JR NZ, .CH_WPN_LOG
        SET 2, A
        LD (P_SPELLS), A
        LD HL, STR_LOG_CHEST_SHAT
        JR .CH_DONE
.CH_WPN_LOG:
        LD HL, STR_LOG_CHEST_WPN
        JR .CH_DONE
.CH_SHD:
        LD HL, (P_SHARDS)
        LD DE, 20
        ADD HL, DE
        LD (P_SHARDS), HL
        LD HL, STR_LOG_CHEST_SHD
.CH_DONE:
        CALL LOG_PUSH
        LD A, SFX_UNLOCK
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

USE_BRAZIER:
        LD (HL), T_BRAZ_OFF
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        INC HL
        SET 2, (HL) ; brazier_used
        LD A, (P_MAX_TORCH)
        LD (P_TORCH), A
        LD HL, STR_LOG_BRAZIER
        CALL LOG_PUSH
        LD A, SFX_HEAL
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

DESCEND_STAIRS:
        LD A, (GAME_MODE)
        OR A
        JR NZ, .DS_99F
        LD A, (P_FLOOR)
        CP 3
        JR Z, .WIN_GAME
        INC A
        LD (P_FLOOR), A
        LD A, SFX_STAIRS
        CALL PSG_PLAY_SFX
        LD A, 35
        LD (FLOOR_TIMER), A
        LD A, ST_FLOOR
        LD (GAME_STATE), A
        CALL CLEAR_SCREEN
        CALL HIDE_SPRITES
        LD HL, STR_DESCENDING
        LD DE, VRAM_PNT + 10*32 + 7
        CALL VRAM_PRINT_STR
        LD A, (P_FLOOR)
        LD B, A
        LD HL, FLOOR_NAMES
        OR A
        JR Z, .DFN_OK
.DFN_LP:
        LD DE, 11
        ADD HL, DE
        DJNZ .DFN_LP
.DFN_OK:
        LD DE, VRAM_PNT + 12*32 + 11
        CALL VRAM_PRINT_STR
        RET
.DS_99F:
        ; 99F Mode: B99F (P_FLOOR==98) -> Victory! Otherwise instant snappy next floor
        LD A, (P_FLOOR)
        CP 98
        JR Z, .WIN_GAME
        INC A
        LD (P_FLOOR), A
        LD A, SFX_STAIRS
        CALL PSG_PLAY_SFX
        CALL UPLOAD_BIOME_WALLS
        CALL GEN_ABYSS_FLOOR
        LD HL, STR_LOG_NEWFLOOR
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_SPRITES
        RET
.WIN_GAME:
        LD A, SFX_VICTORY
        CALL PSG_PLAY_SFX
        LD A, ST_VICTORY
        LD (GAME_STATE), A
        CALL DRAW_VICTORY
        RET

TICK_FLOOR_TRANS:
        LD HL, FLOOR_TIMER
        DEC (HL)
        RET NZ
        CALL UPLOAD_BIOME_WALLS
        CALL GEN_FLOOR
        CALL LOAD_ROOM
        CALL DRAW_HUD_FRAME
        LD HL, STR_LOG_NEWFLOOR
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        LD A, ST_PLAY
        LD (GAME_STATE), A
        RET

; ============================================================================
; Flip-Screen Room Transition (4-frame crisp black wipe)
; ============================================================================
TRIGGER_FLIP_N:
        LD A, (P_ROOM)
        SUB 8
        LD (FLIP_NEXT_ROOM), A
        LD A, DOOR_X
        LD (FLIP_NEXT_X), A
        LD A, PF_H - 2
        LD (FLIP_NEXT_Y), A
        JR START_FLIP
TRIGGER_FLIP_S:
        LD A, (P_ROOM)
        ADD A, 8
        LD (FLIP_NEXT_ROOM), A
        LD A, DOOR_X
        LD (FLIP_NEXT_X), A
        LD A, 1
        LD (FLIP_NEXT_Y), A
        JR START_FLIP
TRIGGER_FLIP_W:
        LD A, (P_ROOM)
        DEC A
        LD (FLIP_NEXT_ROOM), A
        LD A, PF_W - 2
        LD (FLIP_NEXT_X), A
        LD A, DOOR_Y
        LD (FLIP_NEXT_Y), A
        JR START_FLIP
TRIGGER_FLIP_E:
        LD A, (P_ROOM)
        INC A
        LD (FLIP_NEXT_ROOM), A
        LD A, 1
        LD (FLIP_NEXT_X), A
        LD A, DOOR_Y
        LD (FLIP_NEXT_Y), A

START_FLIP:
        XOR A
        LD (POP0_TIMER), A
        LD (POP1_TIMER), A
        LD A, 4
        LD (FLIP_TIMER), A
        LD A, ST_FLIP
        LD (GAME_STATE), A
        CALL HIDE_SPRITES
        ; Blank playfield 21x19 briefly
        LD B, PF_H
        LD HL, VRAM_PNT
.FL_CLR:
        PUSH BC
        PUSH HL
        LD BC, PF_W
        LD A, T_VOID
        CALL BIOS_FILVRM
        POP HL
        LD DE, 32
        ADD HL, DE
        POP BC
        DJNZ .FL_CLR
        RET

TICK_FLIP:
        LD HL, FLIP_TIMER
        DEC (HL)
        RET NZ
        LD A, (FLIP_NEXT_ROOM)
        LD (P_ROOM), A
        LD A, (FLIP_NEXT_X)
        LD (P_X), A
        LD A, (FLIP_NEXT_Y)
        LD (P_Y), A
        ; Room transition drains 1 torch
        LD A, (P_TORCH)
        OR A
        JR Z, .FL_LOAD
        DEC A
        LD (P_TORCH), A
.FL_LOAD:
        CALL LOAD_ROOM
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_SPRITES
        LD A, ST_PLAY
        LD (GAME_STATE), A
        RET

; ============================================================================
; Spells & Consumables (SPARK, BLINK, SHATTER, POTION, OIL)
; ============================================================================
ACTION_CYCLE_SPELL:
        LD A, (P_CUR_SPELL)
        INC A
        CP 3
        JR C, .CS_CHK
        XOR A
.CS_CHK:
        LD B, A
        LD C, 1
        OR A
        JR Z, .CS_BIT
.CS_SH:
        SLA C
        DEC A
        JR NZ, .CS_SH
.CS_BIT:
        LD A, (P_SPELLS)
        AND C
        JR Z, .CS_DEF
        LD A, B
        LD (P_CUR_SPELL), A
        CALL UPDATE_HUD
        RET
.CS_DEF:
        XOR A
        LD (P_CUR_SPELL), A
        CALL UPDATE_HUD
        RET

ACTION_USE_POTION:
        LD A, (P_POTIONS)
        OR A
        JR NZ, .DO_POT
        LD HL, STR_LOG_NO_POT
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.DO_POT:
        DEC A
        LD (P_POTIONS), A
        LD A, (P_HP)
        ADD A, 6
        LD B, A
        LD A, (P_MAX_HP)
        CP B
        JR NC, .POT_OK
        LD B, A
.POT_OK:
        LD A, B
        LD (P_HP), A
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, 6
        LD B, '+'
        LD C, 1
        CALL SPAWN_POPUP
        LD HL, STR_LOG_USE_POT
        CALL LOG_PUSH
        LD A, SFX_HEAL
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

ACTION_USE_OIL:
        LD A, (P_OILS)
        OR A
        JR NZ, .DO_OIL
        LD HL, STR_LOG_NO_OIL
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.DO_OIL:
        DEC A
        LD (P_OILS), A
        LD A, (P_TORCH)
        ADD A, 15
        LD B, A
        LD A, (P_MAX_TORCH)
        CP B
        JR NC, .OIL_OK
        LD B, A
.OIL_OK:
        LD A, B
        LD (P_TORCH), A
        LD HL, STR_LOG_USE_OIL
        CALL LOG_PUSH
        LD A, SFX_HEAL
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

ACTION_WAIT:
        LD HL, STR_LOG_WAIT
        CALL LOG_PUSH
        JP END_PLAYER_TURN

ACTION_TOGGLE_VISION:
        LD A, (VISION_MODE)
        XOR 1
        LD (VISION_MODE), A
        OR A
        JR NZ, .ATV_GLOW
        LD HL, STR_LOG_VIS_MEM
        JR .ATV_LOG
.ATV_GLOW:
        LD HL, STR_LOG_VIS_GLOW
.ATV_LOG:
        CALL LOG_PUSH
        LD A, SFX_STEP
        CALL PSG_PLAY_SFX
        CALL RENDER_ROOM
        RET

ACTION_CAST_SPELL:
        LD A, (P_CUR_SPELL)
        CP 0
        JR Z, CAST_SPARK
        CP 1
        JP Z, CAST_BLINK
        JP CAST_SHATTER

CAST_SPARK:
        LD A, (P_MP)
        CP 1
        JR NC, .SPK_GO
        LD HL, STR_LOG_NO_MP
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.SPK_GO:
        DEC A
        LD (P_MP), A
        LD A, SFX_SPELL
        CALL PSG_PLAY_SFX
        ; Trace ray up to 6 tiles in P_DIR
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD B, 6
.RAY_LP:
        PUSH BC
        CALL STEP_DIR_DE
        CALL FIND_ENEMY_AT
        JR C, .RAY_HIT
        ; Stop on wall
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        LD B, A
        AND 0xF0
        CP 0x80
        JR Z, .RAY_MISS
        LD A, B
        CP T_PILLAR
        JR Z, .RAY_MISS
        POP BC
        DJNZ .RAY_LP
        LD HL, STR_LOG_SPARK_MISS
        CALL LOG_PUSH
        JP END_PLAYER_TURN
.RAY_MISS:
        POP BC
        LD HL, STR_LOG_SPARK_MISS
        CALL LOG_PUSH
        JP END_PLAYER_TURN
.RAY_HIT:
        POP BC
        ; Show Spark FX at (D,E)
        LD A, D
        LD (FX_X), A
        LD A, E
        LD (FX_Y), A
        LD A, 1
        LD (FX_TYPE), A
        LD A, 8
        LD (FX_TIMER), A
        ; Damage = ATK + 1 (ignores DEF)
        CALL GET_TOTAL_ATK
        INC A
        LD (FMT_NUM), A
        PUSH AF
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD HL, STR_LOG_SPARK_HIT
        CALL LOG_PUSH_FMT
        POP AF
        PUSH AF
        LD D, (IX+2)
        LD E, (IX+3)
        LD B, '-'
        LD C, 0
        CALL SPAWN_POPUP
        POP AF
        CALL DAMAGE_ENEMY_IX
        JP END_PLAYER_TURN

CAST_BLINK:
        LD A, (P_MP)
        CP 2
        JR NC, .BLK_GO
        LD HL, STR_LOG_NO_MP
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.BLK_GO:
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        CALL STEP_DIR_DE
        CALL STEP_DIR_DE
        ; Bounds check (1..19, 1..17)
        LD A, D
        CP 1
        RET C
        CP PF_W - 1
        RET NC
        LD A, E
        CP 1
        RET C
        CP PF_H - 1
        RET NC
        ; Must be empty floor & no enemy
        CALL FIND_ENEMY_AT
        RET C
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        LD B, A
        AND 0xF0
        CP 0x80
        RET Z
        LD A, B
        CP T_PILLAR
        RET Z
        ; Commit blink!
        LD A, (P_MP)
        SUB 2
        LD (P_MP), A
        LD A, D
        LD (P_X), A
        LD A, E
        LD (P_Y), A
        LD HL, STR_LOG_BLINK
        CALL LOG_PUSH
        LD A, SFX_SPELL
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN

CAST_SHATTER:
        LD A, (P_MP)
        CP 2
        JR NC, .SHT_GO
        LD HL, STR_LOG_NO_MP
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.SHT_GO:
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        CALL STEP_DIR_DE
        ; Enemy in front?
        CALL FIND_ENEMY_AT
        JR C, .SHT_ENEMY
        ; Cracked wall in front?
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_CRACK
        RET NZ
        LD (HL), T_FLOOR
        LD A, (P_MP)
        SUB 2
        LD (P_MP), A
        LD HL, STR_LOG_SHAT_WALL
        CALL LOG_PUSH
        LD A, SFX_SHATTER
        CALL PSG_PLAY_SFX
        JP END_PLAYER_TURN
.SHT_ENEMY:
        LD A, (P_MP)
        SUB 2
        LD (P_MP), A
        LD (IX+9), 2 ; Stun 2 turns
        CALL GET_TOTAL_ATK
        ADD A, 3
        LD (FMT_NUM), A
        PUSH AF
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD HL, STR_LOG_SHAT_HIT
        CALL LOG_PUSH_FMT
        LD A, SFX_SHATTER
        CALL PSG_PLAY_SFX
        POP AF
        PUSH AF
        LD D, (IX+2)
        LD E, (IX+3)
        LD B, '-'
        LD C, 0
        CALL SPAWN_POPUP
        POP AF
        CALL DAMAGE_ENEMY_IX
        JP END_PLAYER_TURN

; Step (D=x, E=y) by 1 tile in P_DIR (0=D, 1=U, 2=L, 3=R)
STEP_DIR_DE:
        LD A, (P_DIR)
        CP 0
        JR NZ, .SD_U
        INC E
        RET
.SD_U:
        CP 1
        JR NZ, .SD_L
        DEC E
        RET
.SD_L:
        CP 2
        JR NZ, .SD_R
        DEC D
        RET
.SD_R:
        INC D
        RET

; ============================================================================
; Combat & Enemy AI Turn Resolution
; ============================================================================
; Find alive enemy at (D=x, E=y). Carry=1 if found, IX=enemy slot
FIND_ENEMY_AT:
        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.FE_LP:
        LD A, (IX+0)
        OR A
        JR Z, .FE_NX
        ; Boss & Mid-Bosses (IDs 10..13) occupy 2x2: [x..x+1, y..y+1]
        LD A, (IX+1)
        CP 10
        JR NC, .FE_BOSS
        LD A, (IX+2)
        CP D
        JR NZ, .FE_NX
        LD A, (IX+3)
        CP E
        JR NZ, .FE_NX
        SCF
        RET
.FE_BOSS:
        LD A, D
        SUB (IX+2)
        CP 2
        JR NC, .FE_NX
        LD A, E
        SUB (IX+3)
        CP 2
        JR NC, .FE_NX
        SCF
        RET
.FE_NX:
        PUSH DE
        LD DE, 16
        ADD IX, DE
        POP DE
        DJNZ .FE_LP
        OR A
        RET

PLAYER_ATTACK_ENEMY:
        ; FX slash at enemy pos
        LD A, (IX+2)
        LD (FX_X), A
        LD A, (IX+3)
        LD (FX_Y), A
        LD A, 2
        LD (FX_TYPE), A
        LD A, 6
        LD (FX_TIMER), A

        ; DMG = MAX(1, total_atk - enemy.def)
        CALL GET_TOTAL_ATK
        SUB (IX+7)
        JR NC, .DMG_NZ
        LD A, 1
.DMG_NZ:
        OR A
        JR NZ, .DMG_OK
        LD A, 1
.DMG_OK:
        LD (FMT_NUM), A
        PUSH AF
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD HL, STR_LOG_HIT
        CALL LOG_PUSH_FMT
        LD A, SFX_HIT
        CALL PSG_PLAY_SFX
        POP AF
        PUSH AF
        LD D, (IX+2)
        LD E, (IX+3)
        LD B, '-'
        LD C, 0
        CALL SPAWN_POPUP
        POP AF
        CALL DAMAGE_ENEMY_IX
        RET

; Apply A damage to enemy at IX
DAMAGE_ENEMY_IX:
        LD B, A
        LD A, (IX+4) ; hp
        SUB B
        JR Z, .E_DIE
        JR C, .E_DIE
        LD (IX+4), A
        RET
.E_DIE:
        LD (IX+0), 0 ; dead
        LD (IX+4), 0
        ; Add shards & kills
        LD HL, (P_SHARDS)
        LD E, (IX+8)
        LD D, 0
        ADD HL, DE
        LD (P_SHARDS), HL
        LD HL, (P_KILLS)
        INC HL
        LD (P_KILLS), HL
        LD A, SFX_KILL
        CALL PSG_PLAY_SFX
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD A, (IX+8)
        LD (FMT_NUM), A
        LD HL, STR_LOG_KILL
        CALL LOG_PUSH_FMT

        ; In 99F Abyss Mode, gain EXP and check Level Up!
        LD A, (GAME_MODE)
        OR A
        JR Z, .NO_LVUP
        LD A, (P_EXP)
        ADD A, (IX+8)
        LD B, A
        LD A, (P_NEXT_EXP)
        CP B
        JR Z, .DO_LVUP
        JR C, .DO_LVUP
        LD A, B
        LD (P_EXP), A
        JR .NO_LVUP
.DO_LVUP:
        LD A, B
        LD HL, P_NEXT_EXP
        SUB (HL)
        LD (P_EXP), A
        ; Increase NEXT_EXP by 5 (cap 95)
        LD A, (HL)
        ADD A, 5
        CP 95
        JR C, .NE_OK
        LD A, 95
.NE_OK:
        LD (HL), A
        ; Level up stats: LV++, MAX_HP+2, HP+4, ATK+1 every 2 levels, DEF+1 every 4 levels
        LD HL, P_LV
        INC (HL)
        LD A, (P_MAX_HP)
        ADD A, 2
        CP 99
        JR C, .MH_OK
        LD A, 99
.MH_OK:
        LD (P_MAX_HP), A
        LD B, A
        LD A, (P_HP)
        ADD A, 4
        CP B
        JR C, .HP_OK
        LD A, B
.HP_OK:
        LD (P_HP), A
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, 4
        LD B, '+'
        LD C, 1
        CALL SPAWN_POPUP
        LD A, (P_LV)
        AND 1
        JR NZ, .LV_LOG
        LD HL, P_ATK
        INC (HL)
        LD A, (P_LV)
        AND 3
        JR NZ, .LV_LOG
        LD HL, P_DEF
        INC (HL)
.LV_LOG:
        LD HL, STR_LOG_LVUP
        CALL LOG_PUSH
        LD A, SFX_HEAL
        CALL PSG_PLAY_SFX
.NO_LVUP:
        ; Check if all enemies in room are dead -> Room Clear Bonus!
        CALL CHECK_ROOM_CLEAR
        RET

CHECK_ROOM_CLEAR:
        LD IY, ENEMY_POOL
        LD B, MAX_ENEMIES
.RC_LP:
        LD A, (IY+0)
        OR A
        RET NZ ; still alive
        LD DE, 16
        ADD IY, DE
        DJNZ .RC_LP

        ; Mark room cleared!
        LD A, (P_ROOM)
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD B, (HL) ; room_type
        INC HL
        SET 1, (HL) ; cleared

        ; Grant +1 MP (+2 MP with MANA CRYSTAL relic)
        LD A, (P_MP)
        INC A
        LD C, A
        LD A, (P_RELIC)
        CP 5
        JR NZ, .MP_CAP
        INC C
.MP_CAP:
        LD A, (P_MAX_MP)
        CP C
        JR NC, .MP_OK
        LD C, A
.MP_OK:
        LD A, C
        LD (P_MP), A
        LD HL, STR_LOG_CLEAR
        CALL LOG_PUSH

        ; Spawn Stairs when Floor Mid-Boss / Final Boss is defeated!
        LD A, (GAME_MODE)
        OR A
        JR NZ, .CRC_99F
        ; 4F Mode: any EXIT room spawns stairs on clear
        LD A, B
        CP RT_EXIT
        RET NZ
        LD A, T_STAIRS
        LD (ROOM_GRID + 9*PF_W + 10), A
        LD A, (P_FLOOR)
        CP 3
        JR Z, .CRC_FINAL
        LD HL, STR_LOG_STAIR_UP
        CALL LOG_PUSH
        RET
.CRC_FINAL:
        LD HL, STR_LOG_BOSS_DOWN
        CALL LOG_PUSH
        RET
.CRC_99F:
        ; 99F Mode: on Mid-Boss (every 10th floor: B10F,B20F..B90F) or B99F, spawn stairs on clear
        CALL IS_ABYSS_BOSS_FLOOR
        RET NC
        LD A, T_STAIRS
        LD (ROOM_GRID + 9*PF_W + 10), A
        LD HL, STR_LOG_STAIR_UP
        CALL LOG_PUSH
        RET

; ============================================================================
; End of Player Turn -> Hazards, Torch Decay, Enemy AI, Refresh Screen
; ============================================================================
END_PLAYER_TURN:
        ; Increment turns
        LD HL, (P_TURNS)
        INC HL
        LD (P_TURNS), HL

        ; Check Spikes under NOVA
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_SPIKE_ON
        JR NZ, .CHK_TORCH
        LD A, (P_RELIC)
        CP 3 ; IRON BOOTS
        JR Z, .CHK_TORCH
        LD A, 2
        CALL HURT_PLAYER
        LD HL, STR_LOG_SPIKE
        CALL LOG_PUSH

.CHK_TORCH:
        ; Drain Torch every 4 turns (8 turns with EMBER RING)
        LD A, (P_RELIC)
        CP 2
        LD B, 0x03
        JR NZ, .TR_M
        LD B, 0x07
.TR_M:
        LD A, (P_TURNS)
        AND B
        JR NZ, .RUN_AI
        LD A, (P_TORCH)
        OR A
        JR NZ, .TR_DEC
        ; Option C: in ABYSS MODE, staying at LT=0 triggers Dark Miasma (-1 HP every 4 turns!)
        LD A, (GAME_MODE)
        OR A
        JR Z, .RUN_AI
        LD HL, STR_LOG_MIASMA
        CALL LOG_PUSH
        LD A, 1
        CALL HURT_PLAYER
        JR .RUN_AI
.TR_DEC:
        DEC A
        LD (P_TORCH), A
        OR A
        JR NZ, .RUN_AI
        LD HL, STR_LOG_DARK
        CALL LOG_PUSH

.RUN_AI:
        LD A, (GAME_STATE)
        CP ST_PLAY
        RET NZ

        LD IX, ENEMY_POOL
        LD B, MAX_ENEMIES
.AI_LP:
        PUSH BC
        LD A, (IX+0)
        OR A
        JP Z, .AI_NEXT
        ; Stunned?
        LD A, (IX+9)
        OR A
        JR Z, .AI_ACT
        DEC A
        LD (IX+9), A
        JP .AI_NEXT
.AI_ACT:
        ; Slimes(1) & Knights(7) act every other turn
        LD A, (IX+1)
        CP 1
        JR Z, .SLOW_CHK
        CP 7
        JR NZ, .DO_CHASE
.SLOW_CHK:
        LD A, (P_TURNS)
        AND 1
        JP Z, .AI_NEXT

.DO_CHASE:
        ; Compute dx = P_X - ex, dy = P_Y - ey
        LD D, (IX+2)
        LD E, (IX+3)
        LD A, (P_X)
        SUB D
        LD B, A ; signed dx
        LD A, (P_Y)
        SUB E
        LD C, A ; signed dy

        ; If Manhattan distance == 1 -> Attack NOVA!
        LD A, B
        BIT 7, A
        JR Z, .ABX
        NEG
.ABX:
        LD H, A
        LD A, C
        BIT 7, A
        JR Z, .ABY
        NEG
.ABY:
        ADD A, H
        CP 1
        JR Z, .E_ATTACK

        ; Move 1 step toward NOVA (axis with larger abs diff)
        LD A, H
        CP L ; dummy, compare |dx| vs |dy|
        LD A, C
        BIT 7, A
        JR Z, .ABY2
        NEG
.ABY2:
        CP H ; carry if |dy| < |dx| -> step X
        JR C, .STEP_X
        ; Step Y
        BIT 7, C
        JR NZ, .SY_UP
        INC E
        JR .TRY_EMOVE
.SY_UP:
        DEC E
        JR .TRY_EMOVE
.STEP_X:
        BIT 7, B
        JR NZ, .SX_L
        INC D
        JR .TRY_EMOVE
.SX_L:
        DEC D

.TRY_EMOVE:
        ; Check bounds & walkable floor
        LD A, E
        CALL GET_GRID_PTR
        LD A, (HL)
        CP T_FLOOR
        JR Z, .EM_OK
        CP T_DOT1
        JR Z, .EM_OK
        CP T_DOT2
        JR Z, .EM_OK
        CP T_GRASS
        JR Z, .EM_OK
        CP T_PEBBLE
        JR Z, .EM_OK
        JR .AI_NEXT
.EM_OK:
        ; Don't step onto player or another enemy
        LD A, (P_X)
        CP D
        JR NZ, .EM_CHK2
        LD A, (P_Y)
        CP E
        JR Z, .AI_NEXT
.EM_CHK2:
        PUSH IX
        CALL FIND_ENEMY_AT
        POP IX
        JR C, .AI_NEXT
        LD (IX+2), D
        LD (IX+3), E
        JR .AI_NEXT

.E_ATTACK:
        ; Enemy DMG = MAX(1, enemy.atk + (torch==0 ? 1 : 0) - total_def)
        LD A, (IX+6)
        LD C, A
        LD A, (P_TORCH)
        OR A
        JR NZ, .EA_ND
        INC C
.EA_ND:
        CALL GET_TOTAL_DEF
        LD B, A
        LD A, C
        SUB B
        JR NC, .EA_NZ
        LD A, 1
.EA_NZ:
        OR A
        JR NZ, .EA_OK
        LD A, 1
.EA_OK:
        LD (FMT_NUM), A
        PUSH AF
        LD A, (IX+1)
        LD (FMT_ENEMY_ID), A
        LD HL, STR_LOG_HURT
        CALL LOG_PUSH_FMT
        POP AF
        CALL HURT_PLAYER

.AI_NEXT:
        LD DE, 16
        ADD IX, DE
        POP BC
        DEC B
        JP NZ, .AI_LP

        ; Re-render room & HUD if still playing
        LD A, (GAME_STATE)
        CP ST_PLAY
        RET NZ
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        RET

HURT_PLAYER:
        PUSH AF ; save DMG
        LD B, A
        LD A, SFX_HURT
        CALL PSG_PLAY_SFX
        POP AF
        LD B, A
        LD A, (P_HP)
        SUB B
        JR Z, .P_DEAD
        JR C, .P_DEAD
        LD (P_HP), A
        LD A, (P_X)
        LD D, A
        LD A, (P_Y)
        LD E, A
        LD A, B ; DMG amount
        LD B, '-'
        LD C, 1
        CALL SPAWN_POPUP
        RET
.P_DEAD:
        XOR A
        LD (P_HP), A
        LD A, ST_GAMEOVER
        LD (GAME_STATE), A
        CALL DRAW_GAMEOVER
        RET

; ============================================================================
; Altar Shop Overlay Menu (Inside 21x19 Playfield)
; ============================================================================
OPEN_ALTAR_MENU:
        XOR A
        LD (ALTAR_CUR), A
        LD A, ST_ALTAR
        LD (GAME_STATE), A
        CALL HIDE_SPRITES
        CALL DRAW_ALTAR_MENU
        RET

DRAW_ALTAR_MENU:
        ; Draw clean 1-bit box in rows 4..13, cols 2..18
        LD B, 10
        LD HL, VRAM_PNT + 4*32 + 2
.AB_LP:
        PUSH BC
        PUSH HL
        LD BC, 17
        LD A, ' '
        CALL BIOS_FILVRM
        POP HL
        LD DE, 32
        ADD HL, DE
        POP BC
        DJNZ .AB_LP

        LD HL, VRAM_PNT + 4*32 + 2
        LD BC, 17
        LD A, T_HDIV
        CALL BIOS_FILVRM
        LD HL, VRAM_PNT + 13*32 + 2
        LD BC, 17
        LD A, T_HDIV
        CALL BIOS_FILVRM

        LD HL, STR_ALT_TITLE
        LD DE, VRAM_PNT + 5*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_1
        LD DE, VRAM_PNT + 7*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_2
        LD DE, VRAM_PNT + 8*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_3
        LD DE, VRAM_PNT + 9*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_4
        LD DE, VRAM_PNT + 10*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_5
        LD DE, VRAM_PNT + 11*32 + 4
        CALL VRAM_PRINT_STR
        LD HL, STR_ALT_EXIT
        LD DE, VRAM_PNT + 12*32 + 4
        CALL VRAM_PRINT_STR

        ; Draw '>' cursor at row (7 + ALTAR_CUR), col 3
        LD A, (ALTAR_CUR)
        ADD A, 7
        LD H, 0
        LD L, A
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        ADD HL, HL
        LD DE, VRAM_PNT + 3
        ADD HL, DE
        LD A, '>'
        CALL BIOS_WRTVRM
        RET

TICK_ALTAR:
        LD A, (INPUT_DIR_TRIG)
        CP 1 ; Up
        JR NZ, .TA_DN
        LD A, (ALTAR_CUR)
        OR A
        JR Z, .TA_BTN
        DEC A
        LD (ALTAR_CUR), A
        CALL DRAW_ALTAR_MENU
        RET
.TA_DN:
        CP 3 ; Down
        JR NZ, .TA_BTN
        LD A, (ALTAR_CUR)
        CP 5
        JR NC, .TA_BTN
        INC A
        LD (ALTAR_CUR), A
        CALL DRAW_ALTAR_MENU
        RET
.TA_BTN:
        LD A, (INPUT_BTN_TRIG)
        BIT 0, A
        RET Z
        LD A, (ALTAR_CUR)
        CP 5 ; Exit
        JR Z, .EXIT_ALTAR
        ; Lookup cost in ALTAR_COSTS
        LD E, A
        LD D, 0
        LD HL, ALTAR_COSTS
        ADD HL, DE
        LD C, (HL) ; cost
        LD HL, (P_SHARDS)
        LD A, H
        OR A
        JR NZ, .CAN_BUY
        LD A, L
        CP C
        JR NC, .CAN_BUY
        LD HL, STR_LOG_NO_SHD
        CALL LOG_PUSH
        LD A, SFX_ERROR
        CALL PSG_PLAY_SFX
        RET
.CAN_BUY:
        ; Deduct shards
        LD E, C
        LD D, 0
        OR A
        SBC HL, DE
        LD (P_SHARDS), HL
        LD A, (ALTAR_CUR)
        CP 0
        JR Z, .BUY_KEY
        CP 1
        JR Z, .BUY_POT
        CP 2
        JR Z, .BUY_OIL
        CP 3
        JR Z, .BUY_HP
        ; Forge ATK +1
        LD HL, P_ATK
        INC (HL)
        JR .BUY_DONE
.BUY_KEY:
        LD HL, P_KEYS
        INC (HL)
        JR .BUY_DONE
.BUY_POT:
        LD HL, P_POTIONS
        INC (HL)
        JR .BUY_DONE
.BUY_OIL:
        LD HL, P_OILS
        INC (HL)
        JR .BUY_DONE
.BUY_HP:
        LD A, (P_MAX_HP)
        ADD A, 4
        LD (P_MAX_HP), A
        LD A, (P_HP)
        ADD A, 4
        LD (P_HP), A
.BUY_DONE:
        LD HL, STR_LOG_BOUGHT
        CALL LOG_PUSH
        LD A, SFX_HEAL
        CALL PSG_PLAY_SFX
        CALL UPDATE_HUD
        RET

.EXIT_ALTAR:
        LD A, ST_PLAY
        LD (GAME_STATE), A
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        RET

; ============================================================================
; Debug Mode Hotkeys (F1..F5, active when DEBUG_MODE == 1)
;   F1: Next Floor (B1F -> B2F -> B3F -> B4F -> B1F)
;   F2: Reveal Full 8x4 Floor Map
;   F3: Full HP/MP/Torch + 3 Keys + Boss Key + 50 Shards + Pot/Oil + All Spells
;   F4: Cycle Staff (0..5) & Relic (1..5)
;   F5: Warp directly to current floor's EXIT / B4F BOSS room
; ============================================================================
HANDLE_DEBUG_KEYS:
        BIT 0, A ; F1: Next Floor
        JP NZ, .DBG_F1
        BIT 1, A ; F2: Reveal Map
        JP NZ, .DBG_F2
        BIT 2, A ; F3: Supplies
        JP NZ, .DBG_F3
        BIT 3, A ; F4: Cycle Gear
        JP NZ, .DBG_F4
        BIT 4, A ; F5: Warp to Exit/Boss
        JP NZ, .DBG_F5
        RET

.DBG_F1:
        LD A, (GAME_MODE)
        OR A
        JR NZ, .DF1_99
        LD A, (P_FLOOR)
        INC A
        AND 0x03
        LD (P_FLOOR), A
        CALL UPLOAD_BIOME_WALLS
        CALL GEN_FLOOR
        CALL LOAD_ROOM
        JR .DF1_DONE
.DF1_99:
        ; In 99F Mode, F1 jumps +10 floors (B01 -> B11 -> ... -> B99 -> B01)
        LD A, (P_FLOOR)
        CP 98
        JR Z, .DF1_WRAP
        ADD A, 10
        CP 98
        JR C, .DF1_SET
        LD A, 98
        JR .DF1_SET
.DF1_WRAP:
        XOR A
.DF1_SET:
        LD (P_FLOOR), A
        CALL UPLOAD_BIOME_WALLS
        CALL GEN_ABYSS_FLOOR
.DF1_DONE:
        LD HL, STR_DBG_FLOOR
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_SPRITES
        LD A, SFX_STAIRS
        CALL PSG_PLAY_SFX
        RET

.DBG_F2:
        LD B, 32
        LD C, 0
.DF2_LP:
        LD A, C
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD A, (HL) ; room_type
        OR A
        JR Z, .DF2_NX
        INC HL     ; flags
        SET 0, (HL) ; visited
.DF2_NX:
        INC C
        DJNZ .DF2_LP
        LD HL, STR_DBG_MAP
        CALL LOG_PUSH
        CALL UPDATE_HUD
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        RET

.DBG_F3:
        LD A, (P_MAX_HP)
        LD (P_HP), A
        LD A, (P_MAX_MP)
        LD (P_MP), A
        LD A, (P_MAX_TORCH)
        LD (P_TORCH), A
        LD A, (P_KEYS)
        ADD A, 3
        CP 99
        JR C, .DF3_K
        LD A, 99
.DF3_K:
        LD (P_KEYS), A
        LD A, 1
        LD (P_BOSS_KEY), A
        LD HL, (P_SHARDS)
        LD DE, 50
        ADD HL, DE
        LD (P_SHARDS), HL
        LD A, (P_POTIONS)
        ADD A, 2
        LD (P_POTIONS), A
        LD A, (P_OILS)
        ADD A, 2
        LD (P_OILS), A
        LD A, 0x07 ; SPARK + BLINK + SHATTER
        LD (P_SPELLS), A
        LD HL, STR_DBG_SUPPLY
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        LD A, SFX_HEAL
        CALL PSG_PLAY_SFX
        RET

.DBG_F4:
        LD A, (P_WPN)
        INC A
        CP 6
        JR C, .DF4_W
        XOR A
.DF4_W:
        LD (P_WPN), A
        LD A, (P_RELIC)
        INC A
        CP 6
        JR C, .DF4_R
        LD A, 1
.DF4_R:
        LD (P_RELIC), A
        LD HL, STR_DBG_GEAR
        CALL LOG_PUSH
        CALL UPDATE_HUD
        LD A, SFX_PICKUP
        CALL PSG_PLAY_SFX
        RET

.DBG_F5:
        LD A, (GAME_MODE)
        OR A
        JR Z, .DF5_4F
        ; In 99F Mode, warp NOVA right next to Stairs (Q3 center - 1)
        LD A, (ABYSS_CENTERS+6)
        DEC A
        LD (P_X), A
        LD A, (ABYSS_CENTERS+7)
        LD (P_Y), A
        LD HL, STR_DBG_EXIT
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_SPRITES
        LD A, SFX_SPELL
        CALL PSG_PLAY_SFX
        RET
.DF5_4F:
        ; Find RT_EXIT room in FLOOR_GRAPH (0..31)
        LD B, 32
        LD C, 0
.DF5_LP:
        LD A, C
        CALL GET_ROOM_PTR
        INC HL
        INC HL
        INC HL
        LD A, (HL)
        CP RT_EXIT
        JR Z, .DF5_FOUND
        INC C
        DJNZ .DF5_LP
        RET
.DF5_FOUND:
        LD A, C
        LD (P_ROOM), A
        LD A, 4
        LD (P_X), A
        LD A, 9
        LD (P_Y), A
        CALL LOAD_ROOM
        LD HL, STR_DBG_EXIT
        CALL LOG_PUSH
        CALL RENDER_ROOM
        CALL UPDATE_HUD
        CALL UPDATE_SPRITES
        LD A, SFX_SPELL
        CALL PSG_PLAY_SFX
        RET
