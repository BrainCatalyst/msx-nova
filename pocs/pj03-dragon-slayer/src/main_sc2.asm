; =============================================================================
; src/main_sc2.asm - DRAGON SLAYER (PC-88 LEVEL 2.0 -> MSX1 SCREEN 2 Edition)
; =============================================================================
    IFNDEF OUT_ROM
        DEFINE OUT_ROM "build/v01/ds_sc2_v01.rom"
    ENDIF
    OUTPUT OUT_ROM

    INCLUDE "src/ram_defs.asm"
    INCLUDE "src/boot_loop.asm"
    INCLUDE "src/sound_input.asm"
    INCLUDE "src/vdp_sc2.asm"
    ASSERT $ <= 0x6000, "SC2 Bank 0 overflow!"
    ds 0x6000 - $, 0xFF

    ORG 0x6000
    INCLUDE "src/core_game.asm"
    ASSERT $ <= 0x8000, "SC2 Bank 1 overflow!"
    ds 0x8000 - $, 0xFF

    ORG 0x8000
Sc4TilePatData: INCBIN "assets/sc4_tiles_pat.bin"
Sc4TileColData: INCBIN "assets/sc4_tiles_col.bin"
SprM2PatData:   INCBIN "assets/spr_m2_pat.bin"
SprSc2ColData:  INCBIN "assets/spr_sc2_col.bin"
Font8x8Data:    INCBIN "assets/font_8x8.bin"

StrTitle6:      db "MSX1 SCREEN 2 (20 MAZES)", 0
StrTopBanner:   db "DRAGON SLAYER L2.0 [MSX1 SC2]   ", 0
    INCLUDE "src/strings.asm"
    ASSERT $ <= 0xA000, "SC2 Bank 2 overflow!"
    ds 0xA000 - $, 0xFF

    ORG 0xA000 : ds 0x2000, 0xFF ; Bank 3
    INCLUDE "src/maze_banks.asm"
