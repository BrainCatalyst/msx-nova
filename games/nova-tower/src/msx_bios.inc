; ==============================================================================
; MSX BIOS Constants, Work Area & MegaROM Bank Switch Macros
; ==============================================================================

; --- MSX Standard BIOS Calls ---
RDSLT   EQU $000C   ; Read byte from slot
WRSLT   EQU $0014   ; Write byte to slot
CALSLT  EQU $001C   ; Inter-slot call
ENASLT  EQU $0024   ; Enable slot
INIT32  EQU $006F   ; Init SCREEN 2 (32x24 text / 256x192 graphics)
CHGMOD  EQU $005F   ; Change VDP mode
DISSCR  EQU $0041   ; Disable screen
ENASCR  EQU $0044   ; Enable screen
WRTVDP  EQU $0047   ; Write to VDP register
VDPREG  EQU $0047
FILVRM  EQU $0056   ; Fill VRAM
LDIRVM  EQU $005C   ; Copy RAM to VRAM
LDIRMV  EQU $0059   ; Copy VRAM to RAM
CHGCLR  EQU $0062   ; Change colors
GTSTCK  EQU $00D5   ; Get joystick status (0=Space/Cursor, 1=Port 1, 2=Port 2)
GTTRIG  EQU $00D8   ; Get trigger button status (0=Space, 1=Port1 BtnA, etc.)
SNSMAT  EQU $0141   ; Read keyboard matrix row

; --- MSX Work Area (System Variables in RAM) ---
FORCLR  EQU $F3E9   ; Foreground color
BAKCLR  EQU $F3EA   ; Background color
BDRCLR  EQU $F3EB   ; Border color
CLIKSW  EQU $F3DB   ; Key click sound switch
JIFFY   EQU $FC9E   ; V-Blank interrupt counter (16-bit)

; --- VRAM Screen 2 Addresses ---
VRAM_PAT_GEN    EQU $0000   ; Pattern Generator Table (0x0000 - 0x17FF, 6KB)
VRAM_PAT_NAME   EQU $1800   ; Pattern Name Table (0x1800 - 0x1AFF, 768 bytes)
VRAM_SPR_ATTR   EQU $1B00   ; Sprite Attribute Table
VRAM_COLOR_TAB  EQU $2000   ; Color Table (0x2000 - 0x37FF, 6KB)
VRAM_SPR_GEN    EQU $3800   ; Sprite Pattern Generator

; --- MegaROM ASCII 16KB Bank Switching (Page 2: 0x8000 - 0xBFFF) ---
; Bank write registers for ASCII 16KB mapper
BANK_REG_PAGE2  EQU $6000   ; Writing bank number (0..7) to $6000 switches $8000-$BFFF

; --- RAM Memory Map ($C000 - $FFFF) ---
RAM_PROGRESS_FLAGS  EQU $C000   ; 880 bytes: 16 bytes/floor x 55 floors
RAM_CURRENT_FLOOR   EQU $C370   ; 121 bytes: Unpacked current floor tile grid (11x11)
RAM_PLAYER_STATE    EQU $C3F0   ; Dynamic player status
; Player status struct:
;   +0: HP (32-bit LE, 4 bytes)
;   +4: ATK (16-bit LE, 2 bytes)
;   +6: DEF (16-bit LE, 2 bytes)
;   +8: GOLD (16-bit LE, 2 bytes)
;  +10: EXP (16-bit LE, 2 bytes)
;  +12: Yellow Keys (1 byte)
;  +13: Blue Keys (1 byte)
;  +14: Red Keys (1 byte)
;  +15: Floor Number (1 byte)
;  +16: Pos X (1 byte: 0..10)
;  +17: Pos Y (1 byte: 0..10)
;  +18: Player Direction (1 byte: 0=Down, 1=Left, 2=Right, 3=Up)
;  +19: Special Items Flags (2 bytes)

RAM_TEMP_BUFFER     EQU $C420   ; Temp calculation buffer / Battle work
RAM_PSG_BUFFER      EQU $C500   ; PSG Sound driver work area
RAM_STACK_TOP       EQU $F380   ; Stack pointer
