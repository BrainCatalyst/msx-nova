; ============================================================================
; NOVA: CRIMSON ECLIPSE — Master Tables, Decks, Strings & Binary Assets
; ============================================================================

; ----------------------------------------------------------------------------
; CardDef Master Table: 26 entries * 16 bytes
;   +0: card_id
;   +1: type
;   +2: base_value
;   +3: base_flags
;   +4: timer_init
;   +5: soul_reward
;   +6..7: art_index (word, 0..25 -> offset = idx * 144 from PORTRAITS_BIN)
;   +8..15: 6-char uppercase name + 2-char/pad (NUL terminated)
; ----------------------------------------------------------------------------
CARD_DEFS:
    ; 0x00 NOVA
    DB CID_NOVA, TYPE_PLAYER, 12, 0, 0, 0
    DW 0
    DB "NOVA  ", 0, 0
    ; 0x01 SHADE IMP
    DB CID_SHADE_IMP, TYPE_ENEMY, 2, FLG_RED, 0, 1
    DW 1
    DB "IMP   ", 0, 0
    ; 0x02 BONE HOUND
    DB CID_BONE_HOUND, TYPE_ENEMY, 3, FLG_RED, 0, 1
    DW 2
    DB "HOUND ", 0, 0
    ; 0x03 BLIGHT BAT
    DB CID_BLIGHT_BAT, TYPE_ENEMY, 4, FLG_RED, 0, 1
    DW 3
    DB "BAT   ", 0, 0
    ; 0x04 ASH WIDOW
    DB CID_ASH_WIDOW, TYPE_ENEMY, 4, FLG_RED, 0, 2
    DW 4
    DB "WIDOW ", 0, 0
    ; 0x05 IRON GOLEM
    DB CID_IRON_GOLEM, TYPE_ENEMY, 5, FLG_RED, 0, 1
    DW 5
    DB "GOLEM ", 0, 0
    ; 0x06 BLOOD CROW
    DB CID_BLOOD_CROW, TYPE_ENEMY, 6, FLG_RED, 0, 1
    DW 6
    DB "CROW  ", 0, 0
    ; 0x07 VOID STALKER
    DB CID_VOID_STALKER, TYPE_ENEMY, 6, FLG_RED, 0, 1
    DW 7
    DB "STALKR", 0, 0
    ; 0x08 GRAVE KNIGHT
    DB CID_GRAVE_KNIGHT, TYPE_ENEMY, 7, FLG_RED, 0, 1
    DW 8
    DB "KNIGHT", 0, 0
    ; 0x09 DREAD EYE
    DB CID_DREAD_EYE, TYPE_ENEMY, 8, FLG_RED, 0, 2
    DW 9
    DB "DREYE ", 0, 0
    ; 0x0A BOSS 1: HOLLOW STAG
    DB CID_HOLLOW_STAG, TYPE_BOSS, 8, FLG_RED | FLG_BOSS_ACT, 0, 3
    DW 10
    DB "STAG  ", 0, 0
    ; 0x0B BOSS 2: CRIMSON MANTIS
    DB CID_CRIMSON_MANTIS, TYPE_BOSS, 11, FLG_RED | FLG_BOSS_ACT, 2, 3
    DW 11
    DB "CMANTS", 0, 0
    ; 0x0C BOSS 3: ECLIPSE NORA
    DB CID_ECLIPSE_NORA, TYPE_BOSS, 14, FLG_RED | FLG_BOSS_ACT, 3, 3
    DW 12
    DB "E.NORA", 0, 0
    ; 0x0D OAK STAFF
    DB CID_OAK_STAFF, TYPE_WEAPON, 4, 0, 0, 0
    DW 13
    DB "STAFF ", 0, 0
    ; 0x0E RUNE BLADE
    DB CID_RUNE_BLADE, TYPE_WEAPON, 6, 0, 0, 0
    DW 14
    DB "BLADE ", 0, 0
    ; 0x0F SILVER LANCE
    DB CID_SILVER_LANCE, TYPE_WEAPON, 8, 0, 0, 0
    DW 15
    DB "LANCE ", 0, 0
    ; 0x10 BLOOD SCYTHE
    DB CID_BLOOD_SCYTHE, TYPE_WEAPON, 10, FLG_CURSED, 0, 0
    DW 16
    DB "SCYTHE", 0, 0
    ; 0x11 HERB VIAL
    DB CID_HERB_VIAL, TYPE_POTION, 4, 0, 0, 0
    DW 17
    DB "HERB  ", 0, 0
    ; 0x12 ELIXIR
    DB CID_ELIXIR, TYPE_POTION, 8, 0, 0, 0
    DW 18
    DB "ELIXIR", 0, 0
    ; 0x13 ROT VIAL
    DB CID_ROT_VIAL, TYPE_POTION, 2, FLG_CURSED, 0, 4
    DW 19
    DB "ROT   ", 0, 0
    ; 0x14 THORN GATE
    DB CID_THORN_GATE, TYPE_TRAP, 3, FLG_RED, 1, 0
    DW 20
    DB "THORN ", 0, 0
    ; 0x15 BLIGHT ORB
    DB CID_BLIGHT_ORB, TYPE_TRAP, 3, FLG_RED, 3, 2
    DW 21
    DB "ORB   ", 0, 0
    ; 0x16 SEAL LOCK
    DB CID_SEAL_LOCK, TYPE_TRAP, 0, FLG_RED | FLG_BLOCK, 0, 0
    DW 22
    DB "SEAL  ", 0, 0
    ; 0x17 SOUL SHARD
    DB CID_SOUL_SHARD, TYPE_SHRINE, 3, 0, 0, 3
    DW 23
    DB "SHARD ", 0, 0
    ; 0x18 PACT ALTAR
    DB CID_PACT_ALTAR, TYPE_SHRINE, 2, 0, 0, 0
    DW 24
    DB "ALTAR ", 0, 0
    ; 0x19 ANCIENT CHEST
    DB CID_ANCIENT_CHEST, TYPE_SHRINE, 15, 0, 0, 0
    DW 25
    DB "CHEST ", 0, 0

; ----------------------------------------------------------------------------
; Floor Deck Templates (20 normal cards per floor; Boss spawns when deck<=3)
; ----------------------------------------------------------------------------
DECK_FLOOR1:
    DB CID_SHADE_IMP, CID_SHADE_IMP, CID_SHADE_IMP
    DB CID_BONE_HOUND, CID_BONE_HOUND, CID_BONE_HOUND
    DB CID_BLIGHT_BAT, CID_BLIGHT_BAT
    DB CID_OAK_STAFF, CID_OAK_STAFF, CID_OAK_STAFF, CID_RUNE_BLADE
    DB CID_HERB_VIAL, CID_HERB_VIAL, CID_ROT_VIAL
    DB CID_THORN_GATE, CID_THORN_GATE
    DB CID_SOUL_SHARD, CID_SOUL_SHARD, CID_PACT_ALTAR

DECK_FLOOR2:
    DB CID_BLIGHT_BAT, CID_BLIGHT_BAT
    DB CID_ASH_WIDOW, CID_ASH_WIDOW
    DB CID_IRON_GOLEM, CID_IRON_GOLEM
    DB CID_BLOOD_CROW, CID_BLOOD_CROW
    DB CID_RUNE_BLADE, CID_RUNE_BLADE, CID_SILVER_LANCE, CID_BLOOD_SCYTHE
    DB CID_HERB_VIAL, CID_ELIXIR, CID_ROT_VIAL
    DB CID_THORN_GATE, CID_BLIGHT_ORB, CID_SEAL_LOCK
    DB CID_SOUL_SHARD, CID_ANCIENT_CHEST

DECK_FLOOR3:
    DB CID_BLOOD_CROW, CID_BLOOD_CROW
    DB CID_VOID_STALKER, CID_VOID_STALKER
    DB CID_GRAVE_KNIGHT, CID_GRAVE_KNIGHT
    DB CID_DREAD_EYE, CID_DREAD_EYE
    DB CID_RUNE_BLADE, CID_SILVER_LANCE, CID_SILVER_LANCE, CID_BLOOD_SCYTHE
    DB CID_ELIXIR, CID_ELIXIR, CID_ROT_VIAL
    DB CID_THORN_GATE, CID_BLIGHT_ORB, CID_BLIGHT_ORB
    DB CID_PACT_ALTAR, CID_ANCIENT_CHEST

FLOOR_BOSS_TBL:
    DB CID_HOLLOW_STAG, CID_CRIMSON_MANTIS, CID_ECLIPSE_NORA

; Pact Beast Cost & Names
PACT_COST_TBL:
    DB 3, 3, 4
PACT_NAME_TBL:
    DW STR_PACT0, STR_PACT1, STR_PACT2
PACT_DESC_TBL:
    DW STR_PDESC0, STR_PDESC1, STR_PDESC2

; ----------------------------------------------------------------------------
; English UI & Log Strings
; ----------------------------------------------------------------------------
STR_TITLE1:   DB "NOVA:", 0
STR_TITLE2:   DB "CRIMSON ECLIPSE", 0
STR_TITLE3:   DB "1-BIT CARD ROGUELIKE", 0
STR_PRESS:    DB "PRESS SPACE / TRIG A", 0
STR_COPY:     DB "BRAIN CATALYST / MSX1", 0

STR_SEL_HDR:  DB "SELECT PACT BEAST", 0
STR_SEL_HLP:  DB "<LEFT/RIGHT>  [SPC] OK", 0

STR_PACT0:    DB "SHADOW MANTIS", 0
STR_PACT1:    DB "MIST FOX     ", 0
STR_PACT2:    DB "EMBER HOUND  ", 0

STR_PDESC0:   DB "COST 3: SWAP ADJACENT ", 0
STR_PDESC1:   DB "COST 3: PURGE & WEAKEN", 0
STR_PDESC2:   DB "COST 4: 3 DMG ALL ADJ ", 0

STR_HUD_DEPTH: DB "DEPTH ", 0
STR_HUD_DECK:  DB "DK:", 0
STR_HUD_SCR:   DB "SC:", 0
STR_HUD_NOVA:  DB "NOVA STATUS", 0
STR_HUD_HP:    DB "HP  ", 0
STR_HUD_WPN:   DB "WPN ", 0
STR_HUD_SOUL:  DB "SOL ", 0
STR_HUD_PACT:  DB "PACT [M/B]", 0
STR_HUD_TGT:   DB "TARGET:", 0
STR_HUD_LOG:   DB "LOG:", 0
STR_HUD_CTRL1: DB "ARW:SEL SPC:GO", 0
STR_HUD_CTRL2: DB "M:PACT  ESC:RS", 0
STR_HUD_TRN:   DB "TURN:", 0
STR_NONE:      DB "NONE  ", 0

STR_TYPE_TBL:
    DW STR_T_PLY, STR_T_ENM, STR_T_BOS, STR_T_WPN, STR_T_POT, STR_T_TRP, STR_T_SHR
STR_T_PLY:    DB "PLAYER", 0
STR_T_ENM:    DB "ENEMY ", 0
STR_T_BOS:    DB "BOSS! ", 0
STR_T_WPN:    DB "WEAPON", 0
STR_T_POT:    DB "ITEM  ", 0
STR_T_TRP:    DB "TRAP  ", 0
STR_T_SHR:    DB "RELIC ", 0

STR_FLR_CLR:  DB "DEPTH CLEARED!", 0
STR_FLR_HEAL: DB "HP +2 RESTORED", 0
STR_VICTORY:  DB "ECLIPSE BROKEN!", 0
STR_GAMEOVER: DB "CONSUMED BY RED", 0
STR_FINAL_SC: DB "FINAL SCORE: ", 0
STR_RANK:     DB "RANK: ", 0
STR_RETRY:    DB "PRESS SPACE TO RETRY", 0

STR_LOG_START: DB "ENTER ECLIPSE", 0
STR_LOG_SLAY:  DB "FOE SLAIN!   ", 0
STR_LOG_HURT:  DB "TOOK DAMAGE! ", 0
STR_LOG_WPN:   DB "EQUIPPED WPN ", 0
STR_LOG_HEAL:  DB "HP RESTORED  ", 0
STR_LOG_ROT:   DB "ROT: -2HP +4S", 0
STR_LOG_TRAP:  DB "TRAP HIT!    ", 0
STR_LOG_SAFE:  DB "TRAP CLEARED ", 0
STR_LOG_LOCK:  DB "SEAL BLOCKED!", 0
STR_LOG_SHARD: DB "SOUL +3      ", 0
STR_LOG_ALTAR: DB "MAX HP +2!   ", 0
STR_LOG_CHEST: DB "CHEST +150PT ", 0
STR_LOG_PACT0: DB "PHASE STEP!  ", 0
STR_LOG_PACT1: DB "PURGE MIST!  ", 0
STR_LOG_PACT2: DB "CRIMSON FANG!", 0
STR_LOG_BOSS:  DB "BOSS APPEARS!", 0
STR_LOG_ORB:   DB "BLIGHT BLAST!", 0

; PSG Dark Gothic Arpeggio Note Periods (12-bit Tone values for AY-3-8910 @ 1.78977MHz)
; D minor gothic progression: D3, F3, A3, Bb3, A3, F3, E3, C#3
BGM_NOTES:
    DW 762, 640, 508, 480, 508, 640, 678, 807
    DW 762, 570, 508, 427, 508, 570, 640, 807

; Card Skill/Trait Icon Table (26 bytes: Tile 2 icon in Tarot Card header)
CARD_TRAIT_TBL:
    DB 0x10                 ; 0x00 NOVA         -> Staff/Pact
    DB 0x0E, 0x0E, 0x0E     ; 0x01..03 IMP/HOUND/BAT -> Star
    DB 0x03                 ; 0x04 ASH WIDOW    -> Soul +2
    DB 0x0E                 ; 0x05 IRON GOLEM   -> Star
    DB 0x0C                 ; 0x06 BLOOD CROW   -> Blood Drop
    DB 0x08                 ; 0x07 VOID STALKER -> Eye
    DB 0x02                 ; 0x08 GRAVE KNIGHT -> Blade
    DB 0x03                 ; 0x09 DREAD EYE    -> Soul +2
    DB 0x07                 ; 0x0A HOLLOW STAG  -> Boss Thorn
    DB 0x0D                 ; 0x0B CRIMSON MANT -> Boss Timer
    DB 0x0F                 ; 0x0C ECLIPSE NORA -> Boss Flame Blast
    DB 0x0E, 0x0E, 0x0E     ; 0x0D..0F STAFF/BLADE/LANCE -> Pure Star
    DB 0x0C                 ; 0x10 BLOOD SCYTHE -> Cursed Blood Drop
    DB 0x01, 0x01           ; 0x11..12 HERB/ELIXIR -> Heart Heal
    DB 0x0C                 ; 0x13 ROT VIAL     -> Cursed Poison/Soul
    DB 0x0D, 0x0D           ; 0x14..15 THORN/ORB -> Hourglass Timer
    DB 0x09                 ; 0x16 SEAL LOCK    -> Lock
    DB 0x03                 ; 0x17 SOUL SHARD   -> Soul Diamond
    DB 0x01                 ; 0x18 PACT ALTAR   -> Heart MaxHP
    DB 0x0E                 ; 0x19 ANCIENT CHST -> Star Bonus

; ----------------------------------------------------------------------------
; Binary Asset Includes (generated by tools/gen_assets.py)
; ----------------------------------------------------------------------------
FONT_BIN:
    INCBIN "build/font.bin"
ICONS_BIN:
    INCBIN "build/icons.bin"
TAROT_FRAME_BIN:
    INCBIN "build/tarot_frame.bin"
SPRITES_BIN:
    INCBIN "build/sprites.bin"
PORTRAITS_BIN:
    INCBIN "build/portraits.bin"
