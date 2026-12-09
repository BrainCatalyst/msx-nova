# NOVA: RUNE MATRIX — MSX1 Isometric 25-Bit XOR Tactical Puzzle & Survival

## 1. System & Hardware Specifications
- **Target Platform**: MSX1 Standard (CPU: Z80A @ 3.58MHz / Main RAM: 16KB / VRAM: 16KB / PSG: AY-3-8910)
- **Media**: 32KB Standard Plain ROM Cartridge (`0x4000 - 0xBFFF`, Page 1 & 2, `nova_rune_matrix.rom`)
- **Screen Mode**: `SCREEN 1` (256x192 pixels, 32x24 tiles, single 256-character Pattern Generator Table at `0x0000`, 32-byte Color Table at `0x2000`, 16x16 Hardware Sprites)
- **UI Language**: 100% English (`TITLE`, `PUZZLE MODE`, `ENDLESS MODE`, `HUD`, `STAGE CLEAR`, `GAME OVER`)

## 2. Core Architecture & Directory Layout
- [HANDOVER.md](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/HANDOVER.md): Complete project handover documentation, build commands, stage guide, and architecture overview
- [tools/generate_stages.py](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/tools/generate_stages.py): Reverse stage generator and exhaustive DFS solver (with memoization) verifying all 30 puzzle stages (Tutorial -> Grandmaster). Outputs:
  - [src/stages_data.h](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/stages_data.h): C header with 30 packed stage records (`13 + N` bytes each, 514 bytes total)
  - [src/stages.bin](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/stages.bin): Raw binary stage data
  - [src/stages_data.inc](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/stages_data.inc): Z80 assembly include table
- [src/nova_rune_matrix.c](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/nova_rune_matrix.c): SDCC C reference implementation of the 25-bit bitwise board model and 12-line clear detector
- [src/nova_rune_matrix.asm](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/src/nova_rune_matrix.asm): Full Z80 implementation of the game engine, isometric `SCREEN 1` renderer (`render_board_iso`), 4-color 2-head-tall Hooded NOVA (BG + 2 overlay sprites), VSYNC sprite rotator, Puzzle & Endless modes, and AY-3-8910 PSG sound driver
- [build.py](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/build.py): Compiles PCG patterns, Color Table, Sprite Patterns, Isometric lookup tables, and assembles [nova_rune_matrix.rom](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/nova_rune_matrix.rom) (32,768 bytes)
- [tools/verify_openmsx.py](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/tools/verify_openmsx.py): Automated openMSX hardware verification script and VRAM-to-PNG capture tool (outputs to `assets_ref/screenshots/`)
- [run_openmsx.sh](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/run_openmsx.sh): One-click launcher for openMSX (`C-BIOS_MSX1_JP`)
- [assets_ref/](file:///Users/tk/Desktop/MSX-NOVA/NOVA_RUNE_MATRIX/assets_ref): Self-contained archive of verified openMSX screenshots (`screenshots/`) and user-uploaded reference art (`user_uploaded/`)

## 3. Controls (Keyboard & Joystick 1)
| Action | Keyboard | Joystick 1 | Description |
|---|---|---|---|
| Move Cursor (NW / SE / SW / NE) | `UP` / `DOWN` / `LEFT` / `RIGHT` | D-Pad | Moves cursor `(x, y)` along the 45-degree isometric axes |
| Place Piece (Trigger A) | `SPACE` or `Z` | Button 1 | Applies XOR placement (`board ^= piece_mask`) |
| Rotate / Stock Swap (Trigger B) | `X`, `M`, or `SHIFT` | Button 2 | **Puzzle**: Rotates piece form / **Endless**: Swaps `CURRENT` & `STOCK` |
| Select Hand Card | `C` or `TAB` | — | Cycles through unused hand cards in Puzzle Mode |
| Undo 1 Move | `U` or `BS` | — | Restores previous board & hand state from 6-deep Undo stack |
| Retry / Restart | `R` | — | Instant reset to initial stage state |
| Return to Title | `Q` | — | Returns to Title Screen |
