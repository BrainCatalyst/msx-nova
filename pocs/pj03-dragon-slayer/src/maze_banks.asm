; =============================================================================
; src/maze_banks.asm - Shared Banks 4..27 (4 empty banks + 20 authentic PC-88 mazes)
; =============================================================================

    OUTPUT OUT_ROM, a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 4
    OUTPUT OUT_ROM, a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 5
    OUTPUT OUT_ROM, a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 6
    OUTPUT OUT_ROM, a : ORG 0xA000 : ds 0x2000, 0xFF ; Bank 7

    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze01.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze02.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze03.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze04.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze05.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze06.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze07.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze08.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze09.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze10.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze11.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze12.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze13.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze14.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze15.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze16.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze17.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze18.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze19.bin" : ds 0xC000 - $, 0xFF
    OUTPUT OUT_ROM, a : ORG 0xA000 : INCBIN "assets/maze20.bin" : ds 0xC000 - $, 0xFF
