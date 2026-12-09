# Technical Specification: PJ02 — Dragon Quest 1 (MSX2 Faithful Recreation)

> **Document Role**: English technical specification accompanying the primary Japanese master specification (`docs/SPEC.md`).

---

## 0. Project Policy & Roadmap
- **Goal**: Full, faithful recreation of the original *Dragon Quest 1* on MSX2 (V9938 SCREEN 5 + PSG 3ch + C-BIOS compatible), pushing hardware limits as a technical showcase.
- **Development Phases**:
  1. **Phase 1 (Current Prototype)**: Field & dungeon verification build (12×12 tile engine, 4-directional facing, 2-layer hero sprites + Princess Gwaelin carry toggle, BG-based NPCs with autonomous movement & dialogue, Smart Action Button, auto-stairs with post-warp facing, darkness + Cheat toggle, Japanese 8×8 font UI).
  2. **Phase 2 (Combat, Spells & Password)**: DQ1-faithful 1-on-1 transparent-BG combat with attack effects, palette-swapped monster sharing, all 10 DQ1 spells, shop QoL features, and FC/MSX-compatible 20-character *Fukkatsu no Jumon* (Spell of Restoration) encoder/decoder.
  3. **Phase 3 (Full Alefgard Campaign)**: All maps from Tantegel Castle to Charlock Castle, all events, all 39 monsters, Princess rescue, and ending.
  4. **Phase 4 (Polish & Post-Game)**: Opening prologue and optional post-Dragonlord content depending on remaining ROM capacity.

---

## 1. Platform, ROM & Compression Architecture
- **Hardware**: MSX2+ / MSX2 (V9938, 128KB VRAM, Z80 3.58MHz, PSG 3ch only, C-BIOS compatible).
- **Display Mode**: SCREEN 5 (256 × 212 px, 16 colors from 512, Sprite Mode 2).
- **ROM Format**: 256KB ASCII8 MegaROM (32 × 8KB banks), expandable to 512KB (64 banks) without mapper changes if needed.
- **ROM Saving Techniques**:
  - **Shared Monster Shapes + 16-Byte Color LUTs**: ~15 base shapes generate all 39 DQ1 monsters via nibble-level palette remapping during VRAM upload (~60% ROM savings).
  - **Horizontal RLE Map Compression**: Compresses the 120×120 Alefgard overworld and interiors into RAM `0xC200`.
  - **DTE Japanese Text Compression**: Compresses frequent 2-character kana sequences into 1-byte tokens.

---

## 2. Layout, Japanese Font & VRAM Map
- **Fixed 3-Region Non-Overlapping UI**:
  - **Viewport** `(0, 0, 168×156)`: 14×13 grid of 12×12 tiles with 6px left/right half-tile offset, centering the hero at `(78, 72)`.
  - **Status Panel** `(168, 0, 88×156)`: Area name, Hero name/LV, HP, MP, GOLD, EXP, Next-LV EXP, Equipment, Keys/Herbs/Torches, Repel/Light/Carry indicators.
  - **Message & Command Panel** `(0, 156, 256×56)`: 8×8 Japanese + ASCII font, up to 30 chars × 4 lines.
- **VRAM 128KB Allocation**:
  - Page 0 (`Y=0..211`): Front buffer + SAT (`0x7600`), Color (`0x7400`), SPGT (`0x7800`).
  - Page 1 (`Y=256..467`): Back buffer (double-buffered 6px × 2-frame scroll).
  - Page 2 (`Y=512..723`): 12×12 tile & BG-NPC bank (21 tiles/row).
  - Page 3 (`Y=768..1023`): 8×8 Japanese font (White at `Y=768..831`, Gold at `Y=832..895`), 8×8 icons, battle staging buffer.

---

## 3. 2-Layer Sprites & BG-Based NPCs
- **2-Layer Hero Sprites**: Uses only 2 hardware sprites per character (Layer A: outlines/accents, Layer B: armor/skin/cape with per-line Mode 2 coloring), keeping within V9938's 8 sprites/line limit for future 4-member party marching (`2 × 4 = 8`).
- **Princess Carry State**: `VarCarryPrincess` dynamically switches sprite pattern/color banks to the 2-layer carrying-princess sprite.
- **BG-Based NPCs**: Rendered as 12×12 tiles via `RamNpcList` (up to 16 NPCs/map × 8 bytes), supporting stationary and autonomous wandering behavior with full collision detection and zero sprite usage.

---

## 4. FC-Faithful Rules, Remake QoL & Cheat Split
- **Included Remake QoL (Password-Safe)**:
  - Smart Action Button (`Space`: auto-runs Talk / Door / Chest / Inspect, or opens Command Menu).
  - Auto-stairs with explicit post-warp facing direction (`7-byte WarpTable`).
  - Directional Talk without sub-prompt; simplified Door unlock with key; 4-speed Message Rate (`Slow / Normal / Fast / Instant`); Repel status display; Next-LV EXP in Status; Shop instant-equip, trade-in, and stat-delta preview; Chest full-bag swap prompt.
- **FC-Faithful Defaults vs. Cheat Toggles**:
  - **Dungeon Darkness**: FC-faithful ON (3×3 dark / 5×5 Torch / 7×7 Radiant) vs. Cheat `F2` (No Darkness).
  - **Return (Zoom)**: Tantegel Castle only vs. Cheat multi-town warp (`F1` debug warp in prototype).
  - **Bag & Expanded Inventory**: None / 8 slots + Herbs/Keys vs. Cheat Bag / 16 slots.
  - **Password Scope**: Cheat-extended bag/extra slots are excluded when encoding the FC/MSX-compatible 120-bit *Fukkatsu no Jumon*.

---

## 5. FC/MSX-Compatible *Fukkatsu no Jumon* (120-bit Password)
- Implements the exact 15-byte (120-bit) bit layout, CRC-16-CCITT (`0x1021`, seed `0x8000`) 8-bit checksum in Byte 0, 5×24-bit byte/6-bit permutation, `+4 + prev (mod 64)` differential scramble, and 64-kana character table so passwords are interchangeable with original Famicom and MSX1/MSX2 DQ1 releases.

---

## 6. Automated Asset Pipeline (`tools/dq1_asset_pipeline.py`)
- Automatically crops black-background sprite sheets via bounding-box detection, quantizes to the 16-color DQ1 palette preserving color 0 transparency, outputs 1 shared 4bpp shape binary per monster family, and generates 16-byte palette-remap LUTs for color variants.
