; =============================================================================
; src/ram_defs.asm - Shared RAM & Constant Definitions (All 4 Editions)
; =============================================================================

ENASLT          equ 0x0024
RSLREG          equ 0x0138
EXPTBL          equ 0xFCC1
SLTTBL          equ 0xFCC5

; Tile IDs (0..23)
TILE_FLOOR      equ 0
TILE_WALL       equ 1
TILE_HOME       equ 2
TILE_GRAVE      equ 3
TILE_DRAG_AURA  equ 4
TILE_GATE       equ 5
TILE_CHEST      equ 6
TILE_DRAG_HEAD  equ 7
TILE_DRAG_LWING equ 8
TILE_DRAG_RWING equ 9
TILE_DRAG_BODY  equ 10
TILE_DRAG_TAIL  equ 11
TILE_SWORD      equ 12
TILE_GOLD       equ 13
TILE_KEY        equ 14
TILE_CROSS      equ 15
TILE_PSTONE     equ 16
TILE_RING       equ 17
TILE_CROWN      equ 18
TILE_POTION     equ 19
TILE_ROCK       equ 20
TILE_CRACK      equ 21
TILE_WARP       equ 22
TILE_SKEL       equ 23

; Unified 16-Sprite Slot Mapping (v01)
SPR_HERO_A      equ 0   ; Hero no-sword step A (DS20 #19)
SPR_HERO_B      equ 1   ; Hero no-sword step B (DS20 #20)
SPR_HERO_SW_A   equ 2   ; Hero sword step A    (DS20 #22)
SPR_HERO_SW_B   equ 3   ; Hero sword step B    (DS20 #23)
SPR_GHOST       equ 4   ; Thief Ghost          (DS20 #6)
SPR_ZOUND       equ 5   ; Zound! Attack FX     (DS20 #1)
SPR_MON_BASE    equ 6   ; Monsters 6..14       (9 types)
SPR_INDICATOR   equ 15  ; Indicator runner     (DS20 #5)

MON_MAX         equ 16
MON_SIZE        equ 8

; RAM Layout (0xC000 - 0xE2FF)
RamMap          equ 0xC000  ; 8000 bytes (80x100)

VarStage        equ 0xE000
VarPx           equ 0xE001
VarPy           equ 0xE002
VarHomeX        equ 0xE003
VarHomeY        equ 0xE004
VarItem         equ 0xE005
VarCrowns       equ 0xE006
VarDragDead     equ 0xE007
VarDragHp       equ 0xE008
VarFreezeTurns  equ 0xE009
VarIndPos       equ 0xE00A
VarIndTick      equ 0xE00B
VarMoveCd       equ 0xE00C
VarMgcCd        equ 0xE00D
VarPrevSp       equ 0xE00E
VarRng          equ 0xE00F
VarHp           equ 0xE010  ; 2B
VarMaxHp        equ 0xE012  ; 2B
VarStr          equ 0xE014  ; 2B
VarMag          equ 0xE016  ; 2B
VarExp          equ 0xE018  ; 2B
VarGold         equ 0xE01A  ; 2B
VarGhostAct     equ 0xE01C
VarGhostX       equ 0xE01D
VarGhostY       equ 0xE01E
VarGhostCarry   equ 0xE01F
VarGhostSteps   equ 0xE020
VarFxTimer      equ 0xE021
VarFxWx         equ 0xE022  ; World X of Zound! FX
VarFxWy         equ 0xE023  ; World Y of Zound! FX
VarRetSet       equ 0xE024
VarRetX         equ 0xE025
VarRetY         equ 0xE026
VarSfxType      equ 0xE027
VarSfxTick      equ 0xE028
VarBgmActive    equ 0xE029
VarBgmPos       equ 0xE02A
VarBgmTick      equ 0xE02B
VarVpX          equ 0xE02C
VarVpY          equ 0xE02D
VarScrRow       equ 0xE02E
VarVpRowCnt     equ 0xE02F
VarTmpX         equ 0xE030
VarTmpY         equ 0xE031
VarSprIdx       equ 0xE032
VarSprRot       equ 0xE033
VarSpawnTick    equ 0xE034
VarHeroStep     equ 0xE035  ; 0 or 1 walking frame toggle!
VarTxtFg        equ 0xE036
VarTxtXb        equ 0xE037
VarTxtY         equ 0xE038
VarVpDirty      equ 0xE039
VarScrX         equ 0xE03A  ; 2B
VarScrY         equ 0xE03C  ; 2B

BufNumStr       equ 0xE040  ; 16B
BufRowTop       equ 0xE050  ; 32B
BufRowBot       equ 0xE070  ; 32B
BufSat          equ 0xE090  ; 96B (up to 24 sprites)
RamCmd          equ 0xE0F0  ; 16B V9938 VDP command block
RamMonsters     equ 0xE100  ; 128B (16 x 8B)
