; ==============================================================================
; PSG Sound Driver for MSX (AY-3-8910 - 3 Sound Channels + Noise)
; ==============================================================================

; --- PSG Register Ports ---
PSG_REG_SELECT  EQU $A0
PSG_DATA_WRITE  EQU $A1
PSG_DATA_READ   EQU $A2

; --- Sound Effect IDs ---
SE_DOOR_OPEN    EQU 1
SE_ITEM_GET     EQU 2
SE_BATTLE_HIT   EQU 3
SE_STAIRS       EQU 4

; --- PSG Driver Work Area in RAM (at RAM_PSG_BUFFER: $C500) ---
PSG_WORK_SE_ID:     DB 0
PSG_WORK_SE_TIMER:  DB 0
PSG_WORK_BGM_PTR:   DW 0
PSG_WORK_BGM_TIMER: DB 0

; --- Initialize PSG Sound Driver ---
PSG_INIT:
    ; Silence all 3 channels (Volume 0 on Ch A, B, C: Regs 8, 9, 10)
    LD A, 8
    OUT (PSG_REG_SELECT), A
    XOR A
    OUT (PSG_DATA_WRITE), A
    
    LD A, 9
    OUT (PSG_REG_SELECT), A
    XOR A
    OUT (PSG_DATA_WRITE), A
    
    LD A, 10
    OUT (PSG_REG_SELECT), A
    XOR A
    OUT (PSG_DATA_WRITE), A
    
    ; Mixer (Reg 7): Tone on Ch A, B, C ($38 = %00111000)
    LD A, 7
    OUT (PSG_REG_SELECT), A
    LD A, $38
    OUT (PSG_DATA_WRITE), A
    
    XOR A
    LD (PSG_WORK_SE_ID), A
    LD (PSG_WORK_SE_TIMER), A
    RET

; --- Play Sound Effect (A = SE_ID) ---
PSG_PLAY_SE:
    LD (PSG_WORK_SE_ID), A
    LD A, 10                        ; 10 frames duration
    LD (PSG_WORK_SE_TIMER), A
    
    ; Immediate Tone trigger for Ch A (Reg 0, 1 = Tone Period, Reg 8 = Volume 15)
    LD A, (PSG_WORK_SE_ID)
    CP SE_DOOR_OPEN
    JR Z, .se_door
    CP SE_ITEM_GET
    JR Z, .se_item
    CP SE_BATTLE_HIT
    JR Z, .se_hit
    CP SE_STAIRS
    JR Z, .se_stairs
    RET

.se_door:
    ; Low pitch creak
    CALL PSG_SET_CH_A_TONE_AND_VOL ; Period=$0250, Vol=14
    RET

.se_item:
    ; High chime
    CALL PSG_SET_CH_A_CHIME
    RET

.se_hit:
    ; Noise / strike
    CALL PSG_SET_NOISE_HIT
    RET

.se_stairs:
    CALL PSG_SET_CH_A_STAIRS
    RET

; --- PSG Frame Update (Called on every V-Blank) ---
PSG_UPDATE:
    LD A, (PSG_WORK_SE_TIMER)
    OR A
    RET Z
    DEC A
    LD (PSG_WORK_SE_TIMER), A
    OR A
    JR NZ, .continue_se

    ; SE Finished: Silence Channel A
    LD A, 8
    OUT (PSG_REG_SELECT), A
    XOR A
    OUT (PSG_DATA_WRITE), A
    LD (PSG_WORK_SE_ID), A
.continue_se:
    RET

; --- Helper Tone / Volume Setters ---
PSG_SET_CH_A_CHIME:
    ; Period = $00A0 (High pitch), Vol = 15
    LD A, 0
    OUT (PSG_REG_SELECT), A
    LD A, $A0
    OUT (PSG_DATA_WRITE), A
    LD A, 1
    OUT (PSG_REG_SELECT), A
    XOR A
    OUT (PSG_DATA_WRITE), A
    LD A, 8
    OUT (PSG_REG_SELECT), A
    LD A, 15
    OUT (PSG_DATA_WRITE), A
    RET

PSG_SET_CH_A_TONE_AND_VOL:
    LD A, 0
    OUT (PSG_REG_SELECT), A
    LD A, $40
    OUT (PSG_DATA_WRITE), A
    LD A, 1
    OUT (PSG_REG_SELECT), A
    LD A, $02
    OUT (PSG_DATA_WRITE), A
    LD A, 8
    OUT (PSG_REG_SELECT), A
    LD A, 14
    OUT (PSG_DATA_WRITE), A
    RET

PSG_SET_NOISE_HIT:
    LD A, 0
    OUT (PSG_REG_SELECT), A
    LD A, $80
    OUT (PSG_DATA_WRITE), A
    LD A, 1
    OUT (PSG_REG_SELECT), A
    LD A, $01
    OUT (PSG_DATA_WRITE), A
    LD A, 8
    OUT (PSG_REG_SELECT), A
    LD A, 15
    OUT (PSG_DATA_WRITE), A
    RET

PSG_SET_CH_A_STAIRS:
    LD A, 0
    OUT (PSG_REG_SELECT), A
    LD A, $F0
    OUT (PSG_DATA_WRITE), A
    LD A, 1
    OUT (PSG_REG_SELECT), A
    LD A, $01
    OUT (PSG_DATA_WRITE), A
    LD A, 8
    OUT (PSG_REG_SELECT), A
    LD A, 12
    OUT (PSG_DATA_WRITE), A
    RET
