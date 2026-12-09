; =============================================================================
; src/main_sc7.asm - DRAGON SLAYER (PC-88 LEVEL 2.0 -> MSX2 SCREEN 7 Edition)
; =============================================================================
    IFNDEF OUT_ROM
        DEFINE OUT_ROM "build/v01/ds_sc7_v01.rom"
    ENDIF
    OUTPUT OUT_ROM

    INCLUDE "src/ram_defs.asm"
    INCLUDE "src/boot_loop.asm"
    INCLUDE "src/sound_input.asm"
    INCLUDE "src/vdp_sc7.asm"
    ASSERT $ <= 0x6000, "SC7 Bank 0 overflow!"
    ds 0x6000 - $, 0xFF

    ORG 0x6000
    INCLUDE "src/core_game.asm"
    ASSERT $ <= 0x8000, "SC7 Bank 1 overflow!"
    ds 0x8000 - $, 0xFF

    ORG 0x8000
Tile32x16Data:  INCBIN "assets/tiles32x16.bin"
Font8x8Data:    INCBIN "assets/font_8x8.bin"
PaletteData:    INCBIN "assets/palette.bin"

StrTitle6:      db "MSX2 SCREEN 7 (20 MAZES)", 0
StrTopBanner:   db "DRAGON SLAYER L2.0 [MSX2 SC7 512x212]   ", 0
    INCLUDE "src/strings.asm"
    ASSERT $ <= 0xA000, "SC7 Bank 2 overflow!"
    ds 0xA000 - $, 0xFF

    ORG 0xA000
Spr32x16Data:   INCBIN "assets/sprites32x16.bin"
    ASSERT $ <= 0xC000, "SC7 Bank 3 overflow!"
    ds 0xC000 - $, 0xFF

    INCLUDE "src/maze_banks.asm"
