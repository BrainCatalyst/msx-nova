; =============================================================================
; src/main_sc4.asm - DRAGON SLAYER (PC-88 LEVEL 2.0 -> MSX2 SCREEN 4 Edition)
; =============================================================================
    IFNDEF OUT_ROM
        DEFINE OUT_ROM "build/v01/ds_sc4_v01.rom"
    ENDIF
    OUTPUT OUT_ROM

    INCLUDE "src/ram_defs.asm"
    INCLUDE "src/boot_loop.asm"
    INCLUDE "src/sound_input.asm"
    INCLUDE "src/vdp_sc4.asm"
    ASSERT $ <= 0x6000, "SC4 Bank 0 overflow!"
    ds 0x6000 - $, 0xFF

    ORG 0x6000
    INCLUDE "src/core_game.asm"
    ASSERT $ <= 0x8000, "SC4 Bank 1 overflow!"
    ds 0x8000 - $, 0xFF

    ORG 0x8000
Sc4TilePatData: INCBIN "assets/sc4_tiles_pat.bin"
Sc4TileColData: INCBIN "assets/sc4_tiles_col.bin"
SprM2PatData:   INCBIN "assets/spr_m2_pat.bin"
SprM2ColData:   INCBIN "assets/spr_m2_col.bin"
Font8x8Data:    INCBIN "assets/font_8x8.bin"
PaletteData:    INCBIN "assets/palette.bin"

StrTitle6:      db "MSX2 SCREEN 4 (20 MAZES)", 0
StrTopBanner:   db "DRAGON SLAYER L2.0 [MSX2 SC4]   ", 0
    INCLUDE "src/strings.asm"
    ASSERT $ <= 0xA000, "SC4 Bank 2 overflow!"
    ds 0xA000 - $, 0xFF

    ORG 0xA000 : ds 0x2000, 0xFF ; Bank 3
    INCLUDE "src/maze_banks.asm"
