; ============================================================================
; NOVA: CRIMSON ECLIPSE — Core Roguelike Logic, Deck, Combat & Pact Skills
; ============================================================================

; 16-bit Xorshift PRNG -> returns random byte in A
RNG_NEXT:
    LD HL, (VAR_RNG_L)
    LD A, H
    OR L
    JR NZ, .ok
    LD HL, 0xACE1           ; Avoid zero lockup
.ok:
    ; HL ^= HL << 7
    LD A, L
    RRCA
    AND 0x80
    LD D, A
    LD A, L
    RRCA
    AND 0x7F
    XOR H
    LD H, A
    ; HL ^= HL >> 9
    LD A, H
    SRL A
    XOR L
    LD L, A
    ; HL ^= HL << 8
    LD A, L
    XOR H
    LD H, A
    LD (VAR_RNG_L), HL
    LD A, L
    RET

; Helper: IX = BOARD_BASE + A * 16
GET_SLOT_PTR:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, BOARD_BASE
    ADD HL, DE
    PUSH HL
    POP IX
    RET

; Helper: Push string HL to 2-line Action Log (scroll line1 -> line2)
LOG_PUSH:
    PUSH HL
    LD HL, LOG_LINE1
    LD DE, LOG_LINE2
    LD BC, 15
    LDIR
    POP HL
    LD DE, LOG_LINE1
    LD BC, 14
    LDIR
    XOR A
    LD (LOG_LINE1 + 14), A
    RET

; Helper: Add DE to PL_SCORE
ADD_SCORE:
    LD HL, (PL_SCORE)
    ADD HL, DE
    LD (PL_SCORE), HL
    RET

; Helper: Add A to PL_SOULS (clamped to PL_MAX_SOULS)
ADD_SOULS:
    LD B, A
    LD A, (PL_SOULS)
    ADD A, B
    LD B, A
    LD A, (PL_MAX_SOULS)
    CP B
    JR NC, .ok
    LD B, A
.ok:
    LD A, B
    LD (PL_SOULS), A
    RET

; ----------------------------------------------------------------------------
; Poll Keyboard + Joystick 1 -> VAR_KEY_NOW / VAR_KEY_TRIG
; ----------------------------------------------------------------------------
READ_INPUT:
    LD A, (VAR_KEY_NOW)
    LD (VAR_KEY_PREV), A
    LD B, 0                 ; accumulated input bits

    ; Cursor keys (stick 0)
    XOR A
    CALL BIOS_GTSTCK
    CALL .map_stick
    ; Joystick 1 (stick 1)
    LD A, 1
    CALL BIOS_GTSTCK
    CALL .map_stick

    ; Space (trig 0) & Joy1 Trig A (trig 1)
    XOR A
    CALL BIOS_GTTRIG
    OR A
    JR Z, .chk_ja
    SET 4, B                ; INP_A
.chk_ja:
    LD A, 1
    CALL BIOS_GTTRIG
    OR A
    JR Z, .chk_jb
    SET 4, B
.chk_jb:
    ; Joy1 Trig B (trig 3)
    LD A, 3
    CALL BIOS_GTTRIG
    OR A
    JR Z, .chk_keys
    SET 5, B                ; INP_B
.chk_keys:
    ; 'M' key (Row 4, bit 2 = 0 active low)
    LD A, 4
    CALL BIOS_SNSMAT
    BIT 2, A
    JR NZ, .chk_shift
    SET 5, B                ; INP_B
.chk_shift:
    ; SHIFT key (Row 6, bit 0)
    LD A, 6
    CALL BIOS_SNSMAT
    BIT 0, A
    JR NZ, .chk_esc
    SET 5, B
.chk_esc:
    ; ESC key (Row 7, bit 2)
    LD A, 7
    CALL BIOS_SNSMAT
    BIT 2, A
    JR NZ, .done
    SET 6, B                ; INP_ESC
.done:
    LD A, B
    LD (VAR_KEY_NOW), A
    LD C, A
    LD A, (VAR_KEY_PREV)
    CPL
    AND C
    LD (VAR_KEY_TRIG), A
    RET

.map_stick:
    CP 1
    JR Z, .u
    CP 3
    JR Z, .r
    CP 5
    JR Z, .d
    CP 7
    JR Z, .l
    RET
.u: SET 0, B
    RET
.d: SET 1, B
    RET
.l: SET 2, B
    RET
.r: SET 3, B
    RET

; ----------------------------------------------------------------------------
; Start a New Run (called after Pact Beast selection)
; ----------------------------------------------------------------------------
GAME_NEW_RUN:
    LD A, 12
    LD (PL_HP), A
    LD (PL_MAX_HP), A
    XOR A
    LD (PL_WPN_ID), A
    LD (PL_WPN_ATK), A
    LD (PL_WPN_FLG), A
    LD (PL_KILLS), A
    LD (PL_CHEST_FLG), A
    LD (PL_BOSS_DEAD), A
    LD HL, 0
    LD (PL_SCORE), HL
    LD (PL_TURNS), HL
    LD A, 2
    LD (PL_SOULS), A
    LD A, 9
    LD (PL_MAX_SOULS), A
    LD A, 1
    LD (PL_FLOOR), A
    LD HL, STR_LOG_START
    CALL LOG_PUSH
    LD HL, STR_LOG_START
    CALL LOG_PUSH
    RET

; ----------------------------------------------------------------------------
; Initialize Current Floor: Copy & Shuffle 20-card Deck, Populate 3x3 Board
; ----------------------------------------------------------------------------
FLOOR_INIT:
    XOR A
    LD (DECK_TOP), A
    LD (DECK_BOSS_IN), A
    LD (PL_BOSS_DEAD), A
    LD A, 20
    LD (DECK_COUNT), A

    ; Copy floor deck template (20 bytes) to DECK_CARDS
    LD A, (PL_FLOOR)
    CP 1
    JR Z, .f1
    CP 2
    JR Z, .f2
    LD HL, DECK_FLOOR3
    JR .cp_dk
.f1:
    LD HL, DECK_FLOOR1
    JR .cp_dk
.f2:
    LD HL, DECK_FLOOR2
.cp_dk:
    LD DE, DECK_CARDS
    LD BC, 20
    LDIR

    ; Fisher-Yates shuffle (i = 19 down to 1)
    LD B, 19
.shuf_lp:
    PUSH BC
    CALL RNG_NEXT
    ; j = A % (B + 1)
    LD C, B
    INC C
.mod_lp:
    CP C
    JR C, .got_j
    SUB C
    JR .mod_lp
.got_j:
    ; Swap DECK_CARDS[B] and DECK_CARDS[A]
    LD E, B
    LD D, 0
    LD HL, DECK_CARDS
    ADD HL, DE
    LD C, (HL)              ; C = deck[i]
    PUSH HL
    LD E, A
    LD D, 0
    LD HL, DECK_CARDS
    ADD HL, DE
    LD A, (HL)              ; A = deck[j]
    LD (HL), C
    POP HL
    LD (HL), A
    POP BC
    DJNZ .shuf_lp

    ; Populate Board: Center (slot 4) = NOVA, others drawn from deck
    LD A, 4
    LD (PL_POS), A
    LD A, 0
.pop_lp:
    PUSH AF
    CP 4
    JR Z, .put_nova
    CALL DRAW_CARD_ID       ; returns A = card_id
    LD B, A
    POP AF
    PUSH AF
    CALL SPAWN_CARD_AT      ; A = slot, B = card_id
    JR .pop_next
.put_nova:
    LD B, CID_NOVA
    CALL SPAWN_CARD_AT
    ; Sync NOVA's value with PL_HP
    LD A, 4
    CALL GET_SLOT_PTR
    LD A, (PL_HP)
    LD (IX+OFF_VAL), A
.pop_next:
    POP AF
    INC A
    CP 9
    JR C, .pop_lp

    ; Select initial valid cursor (slot 1 = above center)
    LD A, 1
    LD (VAR_CUR_POS), A
    LD A, 0
    LD (VAR_CUR_DIR), A

    CALL VDP_SETUP_BOARD_PNT
    CALL VDP_RENDER_DIRTY_CARDS
    CALL VDP_UPDATE_HUD
    CALL VDP_UPDATE_SPRITES
    RET

; Draw next Card ID from Floor Deck -> A
DRAW_CARD_ID:
    ; If ANCIENT CHEST bonus active, guarantee Weapon or Potion
    LD A, (PL_CHEST_FLG)
    OR A
    JR Z, .chk_boss
    XOR A
    LD (PL_CHEST_FLG), A
    CALL RNG_NEXT
    AND 1
    JR Z, .chest_wpn
    LD A, CID_ELIXIR
    RET
.chest_wpn:
    LD A, CID_SILVER_LANCE
    RET

.chk_boss:
    ; Spawn Floor Boss when DECK_COUNT <= 3 and not yet spawned
    LD A, (DECK_BOSS_IN)
    OR A
    JR NZ, .normal_draw
    LD A, (DECK_COUNT)
    CP 4
    JR NC, .normal_draw
    LD A, 1
    LD (DECK_BOSS_IN), A
    LD HL, STR_LOG_BOSS
    CALL LOG_PUSH
    LD A, SFX_BOSS
    CALL PSG_PLAY_SFX
    LD A, (PL_FLOOR)
    DEC A
    LD E, A
    LD D, 0
    LD HL, FLOOR_BOSS_TBL
    ADD HL, DE
    LD A, (HL)
    RET

.normal_draw:
    LD A, (DECK_COUNT)
    OR A
    JR Z, .empty_refill
    DEC A
    LD (DECK_COUNT), A
    LD A, (DECK_TOP)
    LD E, A
    INC A
    LD (DECK_TOP), A
    LD D, 0
    LD HL, DECK_CARDS
    ADD HL, DE
    LD A, (HL)
    RET

.empty_refill:
    ; If deck empty while boss still alive, feed helpful loop cards
    CALL RNG_NEXT
    AND 3
    JR Z, .er_wpn
    CP 1
    JR Z, .er_hp
    CP 2
    JR Z, .er_soul
    LD A, CID_SHADE_IMP
    RET
.er_wpn:
    LD A, CID_RUNE_BLADE
    RET
.er_hp:
    LD A, CID_HERB_VIAL
    RET
.er_soul:
    LD A, CID_SOUL_SHARD
    RET

; Spawn Card ID B into Board Slot A (0..8)
SPAWN_CARD_AT:
    PUSH BC
    CALL GET_SLOT_PTR       ; IX = BOARD[A]
    POP BC
    LD A, B
    ; Lookup CardDef = CARD_DEFS + B * 16
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, CARD_DEFS
    ADD HL, DE              ; HL = &CARD_DEFS[B]

    LD A, (HL)
    LD (IX+OFF_CID), A
    INC HL
    LD A, (HL)
    LD (IX+OFF_TYPE), A
    INC HL
    LD A, (HL)
    LD (IX+OFF_VAL), A
    LD (IX+OFF_MAXVAL), A
    INC HL
    LD A, (HL)
    LD (IX+OFF_FLAGS), A
    INC HL
    LD A, (HL)
    LD (IX+OFF_TIMER), A
    LD A, 1
    LD (IX+OFF_DIRTY), A
    RET

; ----------------------------------------------------------------------------
; Handle Player Input in ST_INPUT
;   Direction keys move Red Cursor to adjacent card (or confirm if pressed twice)
;   Space / Trigger A confirms move onto VAR_CUR_POS
;   M / Shift / Trigger B activates Pact Beast Skill
; ----------------------------------------------------------------------------
HANDLE_GAME_INPUT:
    LD A, (VAR_KEY_TRIG)
    OR A
    RET Z

    ; ESC -> return to Title
    BIT 6, A
    JR Z, .chk_pact
    LD A, ST_TITLE
    LD (VAR_STATE), A
    CALL DRAW_TITLE_SCREEN
    RET

.chk_pact:
    ; Trigger B -> Pact Skill
    BIT 5, A
    JR Z, .chk_act
    JP EXECUTE_PACT_SKILL

.chk_act:
    ; Trigger A -> Execute Move onto VAR_CUR_POS
    BIT 4, A
    JR Z, .chk_dirs
    JP EXECUTE_MOVE

.chk_dirs:
    ; Check Up(0), Down(1), Left(2), Right(3)
    BIT 0, A
    JR NZ, .dir_up
    BIT 1, A
    JR NZ, .dir_dn
    BIT 2, A
    JR NZ, .dir_lt
    BIT 3, A
    JR NZ, .dir_rt
    RET

.dir_up:
    LD D, 0                 ; dir=0
    LD B, 0xFF              ; dr=-1
    LD C, 0                 ; dc=0
    JR .try_dir
.dir_dn:
    LD D, 1
    LD B, 1
    LD C, 0
    JR .try_dir
.dir_lt:
    LD D, 2
    LD B, 0
    LD C, 0xFF
    JR .try_dir
.dir_rt:
    LD D, 3
    LD B, 0
    LD C, 1

.try_dir:
    ; Compute NOVA (r0, c0)
    LD A, (PL_POS)
    LD E, 0
.dv3:
    CP 3
    JR C, .grc
    SUB 3
    INC E
    JR .dv3
.grc:
    ; E = r0, A = c0
    ADD A, C                ; c1
    CP 3
    RET NC                  ; out of bounds
    LD L, A
    LD A, E
    ADD A, B                ; r1
    CP 3
    RET NC                  ; out of bounds
    ; target slot = r1*3 + c1
    LD H, A
    ADD A, A
    ADD A, H
    ADD A, L                ; A = target slot (0..8)

    ; If already pointing at this slot, double-tap executes move immediately!
    LD HL, VAR_CUR_POS
    CP (HL)
    JR Z, .quick_go
    LD (HL), A
    LD A, D
    LD (VAR_CUR_DIR), A
    LD A, SFX_CURSOR
    CALL PSG_PLAY_SFX
    CALL VDP_UPDATE_HUD
    CALL VDP_UPDATE_SPRITES
    RET
.quick_go:
    JP EXECUTE_MOVE

; ----------------------------------------------------------------------------
; Execute Move from PL_POS to VAR_CUR_POS
; ----------------------------------------------------------------------------
EXECUTE_MOVE:
    LD A, (VAR_CUR_POS)
    CP 9
    RET NC
    CALL GET_SLOT_PTR       ; IX = target card

    ; Check impassable flag (SEAL LOCK)
    LD A, (IX+OFF_FLAGS)
    BIT 3, A
    JR Z, .can_move
    LD HL, STR_LOG_LOCK
    CALL LOG_PUSH
    LD A, SFX_DENY
    CALL PSG_PLAY_SFX
    CALL VDP_UPDATE_HUD
    RET

.can_move:
    ; Increment Turn counter
    LD HL, (PL_TURNS)
    INC HL
    LD (PL_TURNS), HL

    ; Dispatch by Card Type
    LD A, (IX+OFF_TYPE)
    CP TYPE_ENEMY
    JP Z, .res_enemy
    CP TYPE_BOSS
    JP Z, .res_enemy
    CP TYPE_WEAPON
    JP Z, .res_weapon
    CP TYPE_POTION
    JP Z, .res_potion
    CP TYPE_TRAP
    JP Z, .res_trap
    CP TYPE_SHRINE
    JP Z, .res_shrine
    JP .finish_move

; --- Enemy / Boss Combat ---
.res_enemy:
    LD B, (IX+OFF_VAL)      ; B = Enemy ATK
    LD A, (PL_WPN_ATK)      ; A = Weapon ATK
    OR A
    JR Z, .unarmed
    CP B
    JR C, .wpn_break
    ; Weapon >= Enemy: 0 HP dmg, WPN -= Enemy
    SUB B
    LD (PL_WPN_ATK), A
    OR A
    JR NZ, .chk_cursed
    XOR A
    LD (PL_WPN_ID), A
    LD (PL_WPN_FLG), A
    JR .chk_cursed
.wpn_break:
    ; Weapon < Enemy: diff = B - A, weapon breaks
    LD C, A
    LD A, B
    SUB C
    LD C, A                 ; C = HP damage
    XOR A
    LD (PL_WPN_ATK), A
    LD (PL_WPN_ID), A
    LD (PL_WPN_FLG), A
    LD A, C
    CALL APPLY_HP_DAMAGE
    JR .post_combat
.unarmed:
    LD A, B
    CALL APPLY_HP_DAMAGE
    JR .post_combat
.chk_cursed:
    ; Blood Scythe curse: -1 HP (min 1)
    LD A, (PL_WPN_FLG)
    BIT 1, A
    JR Z, .slay_clean
    LD A, (PL_HP)
    CP 2
    JR C, .slay_clean
    DEC A
    LD (PL_HP), A
.slay_clean:
    LD HL, STR_LOG_SLAY
    CALL LOG_PUSH
    LD A, SFX_SLASH
    CALL PSG_PLAY_SFX
    LD A, 0                 ; slash FX
    CALL TRIGGER_FX
.post_combat:
    ; Score += Enemy ATK * 10
    LD A, (IX+OFF_VAL)
    LD L, A
    LD H, 0
    ADD HL, HL              ; *2
    LD D, H
    LD E, L
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, DE              ; *10
    EX DE, HL
    CALL ADD_SCORE

    ; Soul reward from CardDef[CID].soul_reward
    LD A, (IX+OFF_CID)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, CARD_DEFS + 5
    ADD HL, DE
    LD A, (HL)
    CALL ADD_SOULS

    ; Kill count & Boss check
    LD A, (PL_KILLS)
    INC A
    LD (PL_KILLS), A
    LD A, (IX+OFF_TYPE)
    CP TYPE_BOSS
    JR NZ, .unlock_seals
    LD A, 1
    LD (PL_BOSS_DEAD), A
    LD A, SFX_BOSS
    CALL PSG_PLAY_SFX
.unlock_seals:
    ; Unlock any SEAL LOCK on board when an enemy is slain
    CALL UNLOCK_ALL_SEALS
    JP .finish_move

; --- Weapon Pickup ---
.res_weapon:
    LD A, (IX+OFF_CID)
    LD (PL_WPN_ID), A
    LD A, (IX+OFF_VAL)
    LD (PL_WPN_ATK), A
    LD A, (IX+OFF_FLAGS)
    LD (PL_WPN_FLG), A
    LD HL, STR_LOG_WPN
    CALL LOG_PUSH
    LD A, SFX_HEAL
    CALL PSG_PLAY_SFX
    JP .finish_move

; --- Potion / Rot Vial ---
.res_potion:
    LD A, (IX+OFF_FLAGS)
    BIT 1, A                ; FLG_CURSED -> ROT VIAL
    JR NZ, .rot_vial
    LD A, (IX+OFF_VAL)
    CALL HEAL_NOVA
    LD HL, STR_LOG_HEAL
    CALL LOG_PUSH
    LD A, SFX_HEAL
    CALL PSG_PLAY_SFX
    JP .finish_move
.rot_vial:
    LD A, 2
    CALL APPLY_HP_DAMAGE
    LD A, 4
    CALL ADD_SOULS
    LD HL, STR_LOG_ROT
    CALL LOG_PUSH
    JP .finish_move

; --- Trap ---
.res_trap:
    LD A, (IX+OFF_CID)
    CP CID_BLIGHT_ORB
    JR Z, .clear_orb
    ; THORN GATE: check FLG_OPEN
    LD A, (IX+OFF_FLAGS)
    BIT 2, A
    JR NZ, .safe_trap
    LD A, 3
    CALL APPLY_HP_DAMAGE
    LD HL, STR_LOG_TRAP
    CALL LOG_PUSH
    JP .finish_move
.clear_orb:
    LD A, 2
    CALL ADD_SOULS
.safe_trap:
    LD HL, STR_LOG_SAFE
    CALL LOG_PUSH
    LD A, SFX_SLIDE
    CALL PSG_PLAY_SFX
    JP .finish_move

; --- Shrine / Relic ---
.res_shrine:
    LD A, (IX+OFF_CID)
    CP CID_SOUL_SHARD
    JR Z, .sh_shard
    CP CID_PACT_ALTAR
    JR Z, .sh_altar
    ; ANCIENT CHEST
    LD DE, 150
    CALL ADD_SCORE
    LD A, 1
    LD (PL_CHEST_FLG), A
    LD HL, STR_LOG_CHEST
    CALL LOG_PUSH
    LD A, SFX_HEAL
    CALL PSG_PLAY_SFX
    JP .finish_move
.sh_shard:
    LD A, 3
    CALL ADD_SOULS
    LD DE, 50
    CALL ADD_SCORE
    LD HL, STR_LOG_SHARD
    CALL LOG_PUSH
    LD A, SFX_HEAL
    CALL PSG_PLAY_SFX
    JP .finish_move
.sh_altar:
    LD A, (PL_MAX_HP)
    ADD A, 2
    CP 21
    JR C, .mhp_ok
    LD A, 20
.mhp_ok:
    LD (PL_MAX_HP), A
    LD A, 2
    CALL HEAL_NOVA
    LD HL, STR_LOG_ALTAR
    CALL LOG_PUSH
    LD A, SFX_PACT
    CALL PSG_PLAY_SFX

; --- Post-Resolution: Death Check, Slide & Refill, Board Tick, Boss Clear ---
.finish_move:
    LD A, (PL_HP)
    OR A
    JP Z, TRIGGER_GAME_OVER

    CALL DO_BOARD_SLIDE_REFILL
    CALL DO_BOARD_TICK

    LD A, (PL_HP)
    OR A
    JP Z, TRIGGER_GAME_OVER

    ; Check Floor Boss Defeated
    LD A, (PL_BOSS_DEAD)
    OR A
    JR Z, .refresh_all
    LD A, (PL_FLOOR)
    CP 3
    JP NC, TRIGGER_VICTORY
    INC A
    LD (PL_FLOOR), A
    LD A, 2
    CALL HEAL_NOVA
    LD A, ST_FLOOR_CLR
    LD (VAR_STATE), A
    LD A, 75
    LD (VAR_SUBSTATE), A
    CALL DRAW_FLOOR_CLEAR_SCREEN
    RET

.refresh_all:
    ; Pick a valid adjacent cursor from new PL_POS
    CALL AUTO_PICK_CURSOR
    CALL VDP_RENDER_DIRTY_CARDS
    CALL VDP_UPDATE_HUD
    CALL VDP_UPDATE_SPRITES
    RET

; Helper: Apply A damage to PL_HP
APPLY_HP_DAMAGE:
    LD B, A
    LD A, (PL_HP)
    SUB B
    JR NC, .alive
    XOR A
.alive:
    LD (PL_HP), A
    LD HL, STR_LOG_HURT
    CALL LOG_PUSH
    LD A, SFX_HURT
    CALL PSG_PLAY_SFX
    LD A, 1
    CALL TRIGGER_FX
    RET

; Helper: Heal NOVA by A (clamped to PL_MAX_HP)
HEAL_NOVA:
    LD B, A
    LD A, (PL_HP)
    ADD A, B
    LD B, A
    LD A, (PL_MAX_HP)
    CP B
    JR NC, .ok
    LD B, A
.ok:
    LD A, B
    LD (PL_HP), A
    RET

; Helper: Start FX sprite (A = type 0/1/2) at VAR_CUR_POS
TRIGGER_FX:
    LD (VAR_ANIM_TYP), A
    LD A, (VAR_CUR_POS)
    LD (VAR_ANIM_POS), A
    LD A, 12
    LD (VAR_ANIM_TMR), A
    RET

; Helper: Convert any SEAL LOCK on board to SOUL SHARD on enemy kill
UNLOCK_ALL_SEALS:
    LD A, 0
.lp:
    PUSH AF
    CALL GET_SLOT_PTR
    LD A, (IX+OFF_CID)
    CP CID_SEAL_LOCK
    JR NZ, .nx
    POP AF
    PUSH AF
    LD B, CID_SOUL_SHARD
    CALL SPAWN_CARD_AT
    LD DE, 100
    CALL ADD_SCORE
.nx:
    POP AF
    INC A
    CP 9
    JR C, .lp
    RET

; ----------------------------------------------------------------------------
; Deterministic 3x3 Board Slide & Deck Refill
; ----------------------------------------------------------------------------
DO_BOARD_SLIDE_REFILL:
    ; Compute (r0,c0) from PL_POS and (r1,c1) from VAR_CUR_POS
    LD A, (PL_POS)
    CALL .idx_to_rc
    LD A, H
    LD (TMP_R0), A
    LD A, L
    LD (TMP_C0), A

    LD A, (VAR_CUR_POS)
    CALL .idx_to_rc
    LD A, H
    LD (TMP_R1), A
    LD A, L
    LD (TMP_C1), A

    ; dr = r1 - r0, dc = c1 - c0
    LD A, (TMP_R1)
    LD B, A
    LD A, (TMP_R0)
    LD C, A
    LD A, B
    SUB C
    LD (TMP_DR), A

    LD A, (TMP_C1)
    LD B, A
    LD A, (TMP_C0)
    LD C, A
    LD A, B
    SUB C
    LD (TMP_DC), A

    ; 1. Move NOVA into VAR_CUR_POS
    LD A, (VAR_CUR_POS)
    LD (PL_POS), A
    LD B, CID_NOVA
    CALL SPAWN_CARD_AT
    LD A, (PL_POS)
    CALL GET_SLOT_PTR
    LD A, (PL_HP)
    LD (IX+OFF_VAL), A

    ; 2. Slide cards behind (TMP_R0, TMP_C0) along (-dr, -dc)
.slide_lp:
    LD A, (TMP_R0)
    LD B, A
    LD A, (TMP_DR)
    LD C, A
    LD A, B
    SUB C                   ; nr = cr - dr
    CP 3
    JR NC, .fill_edge
    LD H, A                 ; H = nr

    LD A, (TMP_C0)
    LD B, A
    LD A, (TMP_DC)
    LD C, A
    LD A, B
    SUB C                   ; nc = cc - dc
    CP 3
    JR NC, .fill_edge
    LD L, A                 ; L = nc

    ; Copy slot(nr, nc) -> slot(cr, cc)
    PUSH HL
    CALL .rc_to_idx         ; A = src idx
    CALL GET_SLOT_PTR       ; IX = src
    PUSH IX
    POP HL                  ; HL = src ptr

    LD A, (TMP_R0)
    LD D, A
    LD A, (TMP_C0)
    LD E, A
    PUSH HL
    LD H, D
    LD L, E
    CALL .rc_to_idx         ; A = dst idx
    CALL GET_SLOT_PTR       ; IX = dst
    PUSH IX
    POP DE                  ; DE = dst ptr
    POP HL                  ; HL = src ptr
    LD BC, SLOT_SIZE
    LDIR
    LD A, 1
    LD (IX+OFF_DIRTY), A

    POP HL                  ; H=nr, L=nc
    LD A, H
    LD (TMP_R0), A
    LD A, L
    LD (TMP_C0), A
    JR .slide_lp

.fill_edge:
    LD A, (TMP_R0)
    LD H, A
    LD A, (TMP_C0)
    LD L, A
    CALL .rc_to_idx         ; A = empty edge slot
    PUSH AF
    CALL DRAW_CARD_ID       ; A = new card_id
    LD B, A
    POP AF
    CALL SPAWN_CARD_AT
    RET

.idx_to_rc:
    LD H, 0
.d3:
    CP 3
    JR C, .ok
    SUB 3
    INC H
    JR .d3
.ok:
    LD L, A
    RET

.rc_to_idx:
    LD A, H
    ADD A, A
    ADD A, H
    ADD A, L
    RET

; ----------------------------------------------------------------------------
; Board Tick: Thorn Gate Toggle, Blight Orb Countdown, Boss Periodic Ability
; ----------------------------------------------------------------------------
DO_BOARD_TICK:
    LD A, 0
.tk_lp:
    PUSH AF
    CALL GET_SLOT_PTR
    LD A, (IX+OFF_CID)
    CP CID_THORN_GATE
    JR Z, .tk_thorn
    CP CID_BLIGHT_ORB
    JR Z, .tk_orb
    CP CID_ECLIPSE_NORA
    JR Z, .tk_nora
    JR .tk_next

.tk_thorn:
    LD A, (IX+OFF_FLAGS)
    XOR FLG_OPEN
    LD (IX+OFF_FLAGS), A
    BIT 2, A
    JR Z, .th_shut
    XOR A
    LD (IX+OFF_VAL), A
    JR .th_dirty
.th_shut:
    LD A, 3
    LD (IX+OFF_VAL), A
.th_dirty:
    LD A, 1
    LD (IX+OFF_DIRTY), A
    JR .tk_next

.tk_orb:
    LD A, (IX+OFF_VAL)
    DEC A
    JR NZ, .orb_set
    ; Countdown hit 0: Blast NOVA for 2 DMG & reset to 3
    LD A, 2
    CALL APPLY_HP_DAMAGE
    LD HL, STR_LOG_ORB
    CALL LOG_PUSH
    LD A, 3
.orb_set:
    LD (IX+OFF_VAL), A
    LD A, 1
    LD (IX+OFF_DIRTY), A
    JR .tk_next

.tk_nora:
    LD A, (IX+OFF_TIMER)
    DEC A
    JR NZ, .nora_set
    LD A, 2
    CALL APPLY_HP_DAMAGE
    LD HL, STR_LOG_ORB
    CALL LOG_PUSH
    LD A, 3
.nora_set:
    LD (IX+OFF_TIMER), A

.tk_next:
    POP AF
    INC A
    CP 9
    JR C, .tk_lp

    ; Sync NOVA's displayed HP card value
    LD A, (PL_POS)
    CALL GET_SLOT_PTR
    LD A, (PL_HP)
    LD (IX+OFF_VAL), A
    LD A, 1
    LD (IX+OFF_DIRTY), A
    RET

; ----------------------------------------------------------------------------
; Execute Pact Beast Skill (Trigger B / M / Shift)
; ----------------------------------------------------------------------------
EXECUTE_PACT_SKILL:
    LD A, (PL_PACT_ID)
    LD E, A
    LD D, 0
    LD HL, PACT_COST_TBL
    ADD HL, DE
    LD B, (HL)              ; B = Soul cost
    LD A, (PL_SOULS)
    CP B
    JR NC, .can_cast
    LD A, SFX_DENY
    CALL PSG_PLAY_SFX
    RET
.can_cast:
    SUB B
    LD (PL_SOULS), A
    LD A, SFX_PACT
    CALL PSG_PLAY_SFX
    LD A, 2                 ; Burst FX
    CALL TRIGGER_FX

    LD A, (PL_PACT_ID)
    OR A
    JR Z, .sk_mantis
    CP 1
    JR Z, .sk_fox
    JP .sk_hound

; Pact 0: SHADOW MANTIS — Swap NOVA with VAR_CUR_POS safely
.sk_mantis:
    LD A, (VAR_CUR_POS)
    CALL GET_SLOT_PTR
    PUSH IX
    POP HL                  ; target card
    LD DE, CARD_PGT_BUF     ; borrow 16B temp
    LD BC, SLOT_SIZE
    LDIR
    ; Move NOVA to target
    LD A, (PL_POS)
    LD B, A                 ; old pos
    LD A, (VAR_CUR_POS)
    LD (PL_POS), A
    PUSH BC
    LD B, CID_NOVA
    CALL SPAWN_CARD_AT
    LD A, (PL_POS)
    CALL GET_SLOT_PTR
    LD A, (PL_HP)
    LD (IX+OFF_VAL), A
    ; Put saved target into old pos
    POP BC
    LD A, B
    CALL GET_SLOT_PTR
    PUSH IX
    POP DE
    LD HL, CARD_PGT_BUF
    LD BC, SLOT_SIZE
    LDIR
    LD A, 1
    LD (IX+OFF_DIRTY), A
    LD HL, STR_LOG_PACT0
    CALL LOG_PUSH
    JP .sk_done

; Pact 1: MIST FOX — Purge traps & weaken all enemies on board by 2 (min 1)
.sk_fox:
    LD A, 0
.fx_lp:
    PUSH AF
    CALL GET_SLOT_PTR
    LD A, (IX+OFF_TYPE)
    CP TYPE_TRAP
    JR Z, .fx_purge
    CP TYPE_ENEMY
    JR Z, .fx_weak
    CP TYPE_BOSS
    JR Z, .fx_weak
    JR .fx_nx
.fx_purge:
    POP AF
    PUSH AF
    LD B, CID_SOUL_SHARD
    CALL SPAWN_CARD_AT
    JR .fx_nx
.fx_weak:
    LD A, (IX+OFF_VAL)
    CP 3
    JR C, .fx_min1
    SUB 2
    JR .fx_st
.fx_min1:
    LD A, 1
.fx_st:
    LD (IX+OFF_VAL), A
    LD A, 1
    LD (IX+OFF_DIRTY), A
.fx_nx:
    POP AF
    INC A
    CP 9
    JR C, .fx_lp
    LD HL, STR_LOG_PACT1
    CALL LOG_PUSH
    JR .sk_done

; Pact 2: EMBER HOUND — Deal 3 damage to all Enemies/Bosses on board
.sk_hound:
    LD A, 0
.hd_lp:
    PUSH AF
    CALL GET_SLOT_PTR
    LD A, (IX+OFF_TYPE)
    CP TYPE_ENEMY
    JR Z, .hd_hit
    CP TYPE_BOSS
    JR Z, .hd_hit
    JR .hd_nx
.hd_hit:
    LD A, (IX+OFF_VAL)
    CP 4
    JR C, .hd_kill
    SUB 3
    LD (IX+OFF_VAL), A
    LD A, 1
    LD (IX+OFF_DIRTY), A
    JR .hd_nx
.hd_kill:
    LD A, (IX+OFF_TYPE)
    CP TYPE_BOSS
    JR NZ, .hd_sp
    LD A, 1
    LD (PL_BOSS_DEAD), A
.hd_sp:
    POP AF
    PUSH AF
    LD B, CID_SOUL_SHARD
    CALL SPAWN_CARD_AT
    LD DE, 50
    CALL ADD_SCORE
.hd_nx:
    POP AF
    INC A
    CP 9
    JR C, .hd_lp
    LD HL, STR_LOG_PACT2
    CALL LOG_PUSH

.sk_done:
    CALL AUTO_PICK_CURSOR
    CALL VDP_RENDER_DIRTY_CARDS
    CALL VDP_UPDATE_HUD
    CALL VDP_UPDATE_SPRITES
    RET

; Pick a valid orthogonally adjacent slot for VAR_CUR_POS
AUTO_PICK_CURSOR:
    LD A, (PL_POS)
    CP 3
    JR C, .pick_dn
    SUB 3                   ; Up is valid
    LD (VAR_CUR_POS), A
    RET
.pick_dn:
    ADD A, 3                ; Down is valid
    LD (VAR_CUR_POS), A
    RET

; ----------------------------------------------------------------------------
; Victory & Game Over Transitions
; ----------------------------------------------------------------------------
TRIGGER_VICTORY:
    ; Clear Bonus: +500 + HP*50
    LD DE, 500
    CALL ADD_SCORE
    LD A, (PL_HP)
    OR A
    JR Z, .v_show
    LD B, A
.v_hp:
    PUSH BC
    LD DE, 50
    CALL ADD_SCORE
    POP BC
    DJNZ .v_hp
.v_show:
    LD A, ST_VICTORY
    LD (VAR_STATE), A
    LD A, 1
    CALL DRAW_END_SCREEN
    RET

TRIGGER_GAME_OVER:
    LD A, ST_GAME_OVER
    LD (VAR_STATE), A
    XOR A
    CALL DRAW_END_SCREEN
    RET
