# ANCHORZ FIELD MSX2 — Technical Port Specification (Phase 1 PoC)

## 1. Overview
- **Source**: *Anchorz Field* (1999, Sammy / WonderSwan, 224×144 8-shade monochrome)
- **Target**: **MSX2** (V9938 VDP, Z80A 3.58 MHz, 64KB RAM, 128KB VRAM)
- **Format**: 32KB Flat `.rom` (`$4000–$BFFF`, C-BIOS compatible)
- **Visual Direction**: High-contrast WonderSwan-inspired **Monotone + Tactical Accent Color** (16 colors from V9938 512-color palette)
- **UI Language**: English
- **Toolchain**: SDCC (`sdcc -mz80`) + `sdasz80` + Python 3 asset/ROM generator

## 2. V9938 Screen & VRAM Architecture
- **Video Mode**: **SCREEN 5** (Graphic 4: 256×212, 4bpp / 16 colors, Sprite Mode 2)
- **Layout**:
  - **Playfield**: `X = 4..195` (192 px), `Y = 10..201` (192 px), framed by a 2 px charcoal ink border (`X = 2..197`, `Y = 8..203`).
  - **Right HUD Panel**: `X = 200..253` (54 px inner width), `Y = 8..203`:
    - Wind Compass (8 directions) + Wind Power bar (`0..3`)
    - 1P Territory `%` (Cobalt accent)
    - Territory Tug-of-War Gauge
    - 2P/CPU Territory `%` (Crimson accent)
    - Turn Counter (`T 01`) & Shot Indicator (`1/3..3/3`)
    - Active Charge (`S / M / L`) & Mode badge
  - **Bottom Status Strip**: `X = 4..251`, `Y = 204..211` (compact 1-line English prompt/feedback).
- **VRAM 4-Page Map (128KB)**:
  - **Page 0 (`$00000–$07FFF`)**: Active display page (Field + HUD)
  - **Page 1 (`$08000–$0FFFF`)**: Offscreen work page (temp anchor lines, flood-fill preview, future 2× zoom)
  - **Page 2 (`$10000–$17FFF`)**: Clean committed field snapshot (instant restore on anchor lost / turn cancel via `HMMM`)
  - **Page 3 (`$18000–$1FFFF`)**: UI icons, wind compass graphics, font tiles

## 3. Custom 16-Color Palette (Monotone + Accent)
| Idx | Name | V9938 RGB (0–7) | Role |
|---|---|---|---|
| 0 | Deep Ink / Trans | `(0,0,0)` | Sprite transparent, outer frame |
| 1 | Charcoal Ink | `(1,1,1)` | Text, panel borders, mountain ridges |
| 2 | Slate Gray | `(2,2,2)` | Out-of-bounds hatching, deep shadow |
| 3 | Mid Gray | `(4,4,4)` | UI bevel shadow, subtle grid dots |
| 4 | Light Gray | `(5,5,5)` | Panel body fill |
| 5 | Warm LCD Paper | `(6,6,5)` | Neutral claimable land |
| 6 | Pure White | `(7,7,7)` | UI highlights, inverted text |
| 7 | **1P Cobalt** | `(1,4,7)` | 1P territory fill & HUD bar |
| 8 | **1P Deep Blue** | `(0,2,5)` | 1P territory border & machine |
| 9 | **2P Crimson** | `(7,2,2)` | 2P/CPU territory fill & HUD bar |
| 10 | **2P Dark Red** | `(4,1,1)` | 2P/CPU border & machine |
| 11 | **Tactical Amber** | `(7,5,0)` | Active anchor line, aim ray, selection |
| 12 | **Signal Gold** | `(7,7,2)` | Flying anchor head, S/M/L aim pips, item |
| 13 | **Steel Teal** | `(1,3,4)` | Sea / river / lake hazard |
| 14 | **Foam Cyan** | `(3,5,6)` | Water shoreline / wave highlights |
| 15 | **Olive Umber** | `(3,3,2)` | Mountain obstacle |

## 4. Logical Map & RAM Budget (64KB MSX2 Safe)
- **Grid Resolution**: `96 × 96` logical cells (`1 cell = 2 × 2 px` on SCREEN 5).
- **Nibble-Packed Grid**: 4 bits/cell → **4,608 bytes** (`$C200` region).
  - `0` = OOB, `1` = Neutral Land, `2` = Water, `3` = Mountain, `4` = 1P, `5` = 2P, `6` = Active Anchor Line, `7` = Item.
- **Flood-Fill Buffers**:
  - Visited 1-bit mask: `96 × 96 / 8` = **1,152 bytes**
  - Scanline stack: **512 bytes**
- Total core map RAM: **~6.3 KB** (comfortably fits inside the 16KB MSX2 Page 3 RAM `$C000–$FFFF`).

## 5. Rules & Mechanics (Faithful to Manual p.12–20)
1. **Launch Placement**: Anchor Machine moves along the player's own territory perimeter.
2. **Aiming & Charge**: 64-angle aiming (`LEFT`/`RIGHT`), `S`/`M`/`L` charge selection (`UP`/`DOWN`) with preview pips on the aim line.
3. **Ballistic Simulation**: 8.8 fixed-point step integration with `weight`, `drag`, and `wind (dx, dy)`.
4. **Hazard & Turn-End Rules**:
   - **Lost + Turn End**: Landing on Water or Mountain; entering/passing through Enemy Territory or Out-of-Bounds.
   - **No Loss + Turn End**: Failing to return to own territory within 3 shots; anchor line self-intersection.
   - **Water Crossing (Manual p.20)**: Passing *over* water without landing in it is legal; only enclosed non-water/non-mountain land cells are captured.
5. **Territory Capture**: On returning to own territory within 3 shots, anchor segments act as walls. Connected components of `CELL_LAND` are flood-filled; the smaller enclosed component(s) are converted to the active player's territory, and `%` shares are recalculated.

## 6. Controls
- **Arrow Keys / Joystick**: Move along perimeter / Rotate aim (`LEFT`/`RIGHT`) / Select Charge `S/M/L` (`UP`/`DOWN`)
- **SPACE / Trigger A**: Confirm / Fire Anchor
- **ESC / Trigger B**: Cancel / Submenu
