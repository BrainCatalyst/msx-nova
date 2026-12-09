; ====================================================
; Tower of the Sorcerer - Monster Parameters Table
; ====================================================

MONSTER_COUNT EQU 19

MONSTER_TABLE:
    ; Green Slime (Tile $3D)
    DB $3D, $00
    DW $0032, $0000 ; HP: 50
    DW $0014               ; ATK: 20
    DW $0001           ; DEF: 1
    DW $0001              ; GOLD: 1
    DW $0001               ; EXP: 1
    DW $0000              ; SPECIAL: 0

    ; Red Slime (Tile $3F)
    DB $3F, $00
    DW $0046, $0000 ; HP: 70
    DW $000F               ; ATK: 15
    DW $0002           ; DEF: 2
    DW $0002              ; GOLD: 2
    DW $0002               ; EXP: 2
    DW $0000              ; SPECIAL: 0

    ; Big Slime (Tile $41)
    DB $41, $00
    DW $00C8, $0000 ; HP: 200
    DW $0023               ; ATK: 35
    DW $000A           ; DEF: 10
    DW $0005              ; GOLD: 5
    DW $0005               ; EXP: 5
    DW $0000              ; SPECIAL: 0

    ; Skeleton A (Tile $43)
    DB $43, $00
    DW $006E, $0000 ; HP: 110
    DW $0019               ; ATK: 25
    DW $0005           ; DEF: 5
    DW $0005              ; GOLD: 5
    DW $0004               ; EXP: 4
    DW $0000              ; SPECIAL: 0

    ; Skeleton B (Tile $45)
    DB $45, $00
    DW $0096, $0000 ; HP: 150
    DW $0028               ; ATK: 40
    DW $0014           ; DEF: 20
    DW $0008              ; GOLD: 8
    DW $0006               ; EXP: 6
    DW $0000              ; SPECIAL: 0

    ; Skeleton C (Tile $47)
    DB $47, $00
    DW $0190, $0000 ; HP: 400
    DW $005A               ; ATK: 90
    DW $0032           ; DEF: 50
    DW $000F              ; GOLD: 15
    DW $000C               ; EXP: 12
    DW $0000              ; SPECIAL: 0

    ; Bat (Tile $4D)
    DB $4D, $00
    DW $0064, $0000 ; HP: 100
    DW $0014               ; ATK: 20
    DW $0005           ; DEF: 5
    DW $0003              ; GOLD: 3
    DW $0002               ; EXP: 2
    DW $0000              ; SPECIAL: 0

    ; Big Bat (Tile $4F)
    DB $4F, $00
    DW $0096, $0000 ; HP: 150
    DW $0041               ; ATK: 65
    DW $001E           ; DEF: 30
    DW $000A              ; GOLD: 10
    DW $0008               ; EXP: 8
    DW $0000              ; SPECIAL: 0

    ; Vampire (Tile $53)
    DB $53, $00
    DW $01BC, $0000 ; HP: 444
    DW $00C7               ; ATK: 199
    DW $0042           ; DEF: 66
    DW $0020              ; GOLD: 32
    DW $0018               ; EXP: 24
    DW $0002              ; SPECIAL: 2

    ; Magician A (Tile $55)
    DB $55, $00
    DW $00FA, $0000 ; HP: 250
    DW $0078               ; ATK: 120
    DW $0046           ; DEF: 70
    DW $0014              ; GOLD: 20
    DW $0011               ; EXP: 17
    DW $0000              ; SPECIAL: 0

    ; Magician B (Tile $57)
    DB $57, $00
    DW $01F4, $0000 ; HP: 500
    DW $0190               ; ATK: 400
    DW $0104           ; DEF: 260
    DW $002D              ; GOLD: 45
    DW $0026               ; EXP: 38
    DW $0000              ; SPECIAL: 0

    ; Knight (Tile $5D)
    DB $5D, $00
    DW $0352, $0000 ; HP: 850
    DW $015E               ; ATK: 350
    DW $00C8           ; DEF: 200
    DW $002D              ; GOLD: 45
    DW $0028               ; EXP: 40
    DW $0000              ; SPECIAL: 0

    ; Gate-Keeper A (Tile $89)
    DB $89, $00
    DW $04B0, $0000 ; HP: 1200
    DW $026C               ; ATK: 620
    DW $0208           ; DEF: 520
    DW $0041              ; GOLD: 65
    DW $0037               ; EXP: 55
    DW $0000              ; SPECIAL: 0

    ; Gate-Keeper B (Tile $8B)
    DB $8B, $00
    DW $07D0, $0000 ; HP: 2000
    DW $02A8               ; ATK: 680
    DW $024E           ; DEF: 590
    DW $0046              ; GOLD: 70
    DW $0041               ; EXP: 65
    DW $0000              ; SPECIAL: 0

    ; Gate-Keeper C (Tile $8D)
    DB $8D, $00
    DW $01C2, $0000 ; HP: 450
    DW $0096               ; ATK: 150
    DW $005A           ; DEF: 90
    DW $0016              ; GOLD: 22
    DW $0013               ; EXP: 19
    DW $0000              ; SPECIAL: 0

    ; Dragon (Tile $95)
    DB $95, $00
    DW $1388, $0000 ; HP: 5000
    DW $03E8               ; ATK: 1000
    DW $0320           ; DEF: 800
    DW $00C8              ; GOLD: 200
    DW $00B4               ; EXP: 180
    DW $0000              ; SPECIAL: 0

    ; Superion Priest (Tile $97)
    DB $97, $00
    DW $0320, $0000 ; HP: 800
    DW $01F4               ; ATK: 500
    DW $01C2           ; DEF: 450
    DW $0037              ; GOLD: 55
    DW $0030               ; EXP: 48
    DW $0000              ; SPECIAL: 0

    ; Magic Master (Tile $99)
    DB $99, $00
    DW $05DC, $0000 ; HP: 1500
    DW $0334               ; ATK: 820
    DW $02BC           ; DEF: 700
    DW $0050              ; GOLD: 80
    DW $004B               ; EXP: 75
    DW $0000              ; SPECIAL: 0

    ; Zeno (Sorcerer) (Tile $9B)
    DB $9B, $00
    DW $270F, $0000 ; HP: 9999
    DW $04B0               ; ATK: 1200
    DW $03E8           ; DEF: 1000
    DW $01F4              ; GOLD: 500
    DW $01F4               ; EXP: 500
    DW $0000              ; SPECIAL: 0

