# Player's Manual & Walkthrough: PJ02 Dragon Quest 1 (MSX2)

> For the primary Japanese manual, see [docs/GUIDE_JA.md](GUIDE_JA.md).

## 1. Controls & Launch (MSX2 / C-BIOS Compatible)
- **ROM**: `build/dq1_msx2_proto.rom` (256KB ASCII8 MegaROM)
- **Title Screen**:
  - `SPACE`: New Game (skippable Opening Prologue -> Tantegel Castle 1F)
  - `P`: **Fukkatsu no Jumon** (interactive 64-kana 20-char entry UI; press `F1` to auto-fill a famous Famicom password)
  - `C` or `F1`: Start in Cheat Mode
- **Exploration**:
  - **Arrow Keys**: 4-directional movement (smooth scrolling)
  - **`SPACE` (Smart Action Button)**: Automatically talks to front BG NPC, unlocks doors with a Key, opens chests, reads signs, or uses counters; opens the Command Menu otherwise.
  - **`X` / `ESC`**: Cancel / Back.
  - **Stairs & Entrances**: Automatic transition with explicit post-warp facing direction.

## 2. QoL Features & Cheat Hotkeys
- **Tiered Armory QoL**: Weapon/Armor shops preview ATK/DEF stat deltas before purchase, equip immediately, and pay half-price trade-in for old gear.
- **Message Speed**: Cycle 4 speeds (`Slow / Normal / Fast / Instant`) under the `さくせん` command.
- **Cheat Hotkeys**:
  - `F1`: Cycle warp across all 12 campaign maps
  - `F2`: Toggle Dungeon Darkness ON/OFF (or **Instant Win** in battle)
  - `F3`: Toggle Princess Gwaelin 2-layer carry sprite ON/OFF
  - `F4`: LV20 + Erdrick's Sword & Armor + Silver Shield + Rainbow Drop + 20,000G + Full Heal
  - `F5`: Toggle Random Encounters ON/OFF

## 3. Campaign Progression (Tantegel -> Charlock Castle)
1. **Tantegel Castle & Town (Maps 0, 2)**: Grab starter chest, upgrade gear in town, and level up.
2. **Garinham & Kol (Maps 4, 5)**: Gather hints and supplies in the NW/NE regions.
3. **Swamp Cave (Map 6, Dark)**: Use Torch/Radiant (or `F2`), defeat the **Dragon**, rescue **Princess Gwaelin** (auto-carry sprite), and escort her back to the King.
4. **Rimuldar (Map 7)**: Refill Magic Keys and receive the **Rainbow Drop** from the Sage.
5. **Hauksness (Map 9) & Cantlin (Map 8)**: Defeat the **Axe Knight** for **Erdrick's Armor** (negates swamp damage), and defeat the **Golem** at Cantlin's gate.
6. **Rainbow Bridge & Charlock Castle (Maps 10, 11)**: Inspect the cape sign at `(42, 33)` to summon the **Rainbow Bridge**, claim **Erdrick's Sword** in B1F, and defeat the **Dragonlord (2-Form Battle)** on the Throne to reach the Ending!

## 4. FC/MSX-Compatible *Fukkatsu no Jumon*
- Talking to the King encodes your live Hero state into an exact 20-character FC/MSX-compatible password (CRC-16-CCITT `0x1021`).
- From the Title Screen (`P`), enter any 20-character Famicom/MSX DQ1 password using the 64-kana grid (`SPACE` select, `X` backspace, `F1` famous preset).
